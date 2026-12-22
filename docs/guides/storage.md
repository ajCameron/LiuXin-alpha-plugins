# Storage: places that hold files

> **PRE-ALPHA — EXPERIMENTAL SOFTWARE.** This is not suitable for production use or
> irreplaceable data, and interfaces may change before 0.3. Never test a storage
> plugin on the only copy of anything.

Write a storage plugin to let LiuXin keep or read files somewhere new, such as a cloud
service, an archive format or another program's folder.

**Status:** stable contracts. Installing the package is not enough: code that starts
LiuXin must [register the backend](#connect-it-to-liuxin).

## Drivers and Stores

There are two layers:

- **A driver** talks to one place. It knows about objects and their addresses there, and
  nothing about the catalogue.
- **A Store** is a place that someone has added to their library. It has an identity
  (a UUID), a name, and settings such as "read-only".

Usually you write only the driver. LiuXin has an adapter that turns any driver into a
Store. Write a Store directly, from `StoreBase`, if your backend isn't about objects in
one place, for example when it wraps another Store.

## A complete driver

This one serves the files in a Git repository, as they were at one commit. It is
read-only and needs the `git` program.

`git_storage.py`:

```python
"""Read files from one commit of a Git repository."""

import subprocess
from collections.abc import Iterator
from io import BytesIO
from typing import BinaryIO
from uuid import UUID

from LiuXin_alpha_plugins.api.storage import (
    EnumerationCompleteness,
    StorageInvalidAddress,
    StorageNotFound,
    StoragePreconditionFailed,
    StorageUnavailable,
)
from LiuXin_alpha_plugins.api.storage.drivers import (
    DriverCapabilities,
    DriverInventoryEntry,
    DriverObjectAddress,
    DriverObjectAddressInput,
    DriverObjectInfo,
    DriverStatus,
    ScopedDriverObjectAddressChecker,
)
from LiuXin_alpha_plugins.storage import StorageDriverBase


class GitDriver(StorageDriverBase[DriverObjectAddress]):
    """Serve the files of one commit; the version of a file is its Git hash."""

    def __init__(self, repository: str, revision: str, store_uuid: UUID) -> None:
        self.repository = repository
        self.revision = revision
        self._commit: str | None = None
        self._checker = ScopedDriverObjectAddressChecker(
            DriverObjectAddress, store_uuid
        )

    # Identity and addresses

    @property
    def root_uri(self) -> str:
        return f"git://{self.repository}"

    @property
    def object_address_checker(
        self,
    ) -> ScopedDriverObjectAddressChecker[DriverObjectAddress]:
        return self._checker

    def parse_object_address(
        self, identifier: DriverObjectAddressInput[DriverObjectAddress]
    ) -> DriverObjectAddress:
        if isinstance(identifier, DriverObjectAddress):
            return self._checker(identifier)
        parts = identifier.split("/")
        if "\0" in identifier or any(part in ("", ".", "..") for part in parts):
            raise StorageInvalidAddress("Use a path such as folder/book.epub")
        return DriverObjectAddress(identifier, self._checker.address_space_uuid)

    @property
    def capabilities(self) -> DriverCapabilities:
        return DriverCapabilities(
            range_reads=True,
            conditional_read=True,
            enumeration=EnumerationCompleteness.COMPLETE,
            prefix_enumeration=True,
        )

    # Starting and stopping

    def startup(self) -> DriverStatus:
        found = self._git("rev-parse", "--verify", f"{self.revision}^{{commit}}")
        self._commit = found.decode().strip()
        return self.status()

    def status(self) -> DriverStatus:
        return DriverStatus(available=self._commit is not None, writable=False)

    def probe(self) -> DriverStatus:
        return self.startup()

    def close(self) -> None:
        self._commit = None

    # Reading

    def stat(
        self, object_address: DriverObjectAddress
    ) -> DriverObjectInfo[DriverObjectAddress]:
        path = self._checker(object_address).value
        for name, version, size in self._files(path):
            if name == path:
                return DriverObjectInfo(object_address, size=size, version=version)
        raise StorageNotFound(path)

    def open_read(
        self,
        object_address: DriverObjectAddress,
        *,
        offset: int = 0,
        length: int | None = None,
        if_version: str | None = None,
    ) -> BinaryIO:
        if offset < 0 or (length is not None and length < 0):
            raise StorageInvalidAddress("A range can't be negative")
        version = self.stat(object_address).version
        assert version is not None
        if if_version not in (None, version):
            raise StoragePreconditionFailed("The file has a different version")
        data = self._git("cat-file", "blob", version)
        return BytesIO(data[offset : None if length is None else offset + length])

    def iter_inventory(
        self, *, prefix: DriverObjectAddress | None = None
    ) -> Iterator[DriverInventoryEntry[DriverObjectAddress]]:
        start = "" if prefix is None else self._checker(prefix).value
        for name, version, size in self._files():
            if name.startswith(start):
                yield DriverInventoryEntry(
                    self.parse_object_address(name), size=size, version=version
                )

    # Talking to Git

    def _files(self, *paths: str) -> Iterator[tuple[str, str, int]]:
        if self._commit is None:
            raise StorageUnavailable("Call startup() before reading")
        listing = self._git("ls-tree", "-r", "-l", "-z", self._commit, "--", *paths)
        for line in listing.decode("utf-8", "surrogateescape").split("\0")[:-1]:
            details, name = line.split("\t", 1)
            _mode, kind, version, size = details.split()
            if kind == "blob":
                yield name, version, int(size)

    def _git(self, *arguments: str) -> bytes:
        try:
            return subprocess.run(
                ["git", "-C", self.repository, *arguments],
                capture_output=True,
                check=True,
            ).stdout
        except (OSError, subprocess.CalledProcessError) as error:
            raise StorageUnavailable("Git could not read the repository") from error
```

`test_git_storage.py`:

```python
import shutil
import subprocess
from uuid import uuid4

import pytest

from LiuXin_alpha_plugins.api.storage import (
    StorageInvalidAddress,
    StorageNotFound,
    StoragePreconditionFailed,
    StorageUnavailable,
)
from git_storage import GitDriver

pytestmark = pytest.mark.skipif(shutil.which("git") is None, reason="needs git")


@pytest.fixture
def repository(tmp_path):
    def git(*arguments):
        identity = ["-c", "user.name=Test", "-c", "user.email=test@example.org"]
        subprocess.run(["git", "-C", tmp_path, *identity, *arguments], check=True)

    git("init", "--quiet")
    (tmp_path / "novels").mkdir()
    (tmp_path / "novels" / "kindred.txt").write_bytes(b"The trouble began")
    git("add", ".")
    git("commit", "--quiet", "-m", "Add a book")
    (tmp_path / "novels" / "kindred.txt").write_bytes(b"Changed later")
    return tmp_path


@pytest.fixture
def driver(repository):
    with GitDriver(str(repository), "HEAD", uuid4()) as driver:
        yield driver


def test_reads_the_committed_file(driver):
    assert driver.read_file("novels/kindred.txt") == b"The trouble began"
    assert driver.read_file("novels/kindred.txt", offset=4, length=7) == b"trouble"
    assert driver.stat_file("novels/kindred.txt").size == 17


def test_lists_every_file(driver):
    names = [entry.object_address.value for entry in driver.iter_inventory()]
    assert names == ["novels/kindred.txt"]


def test_missing_files_are_not_errors_of_another_kind(driver):
    assert not driver.file_exists("novels/none.txt")
    for path in ("novels/none.txt", "novels"):
        with pytest.raises(StorageNotFound):
            driver.read_file(path)


@pytest.mark.parametrize("path", ["", "/etc/passwd", "../secret", "a//b"])
def test_odd_paths_are_refused(driver, path):
    with pytest.raises(StorageInvalidAddress):
        driver.read_file(path)


def test_a_changed_file_is_noticed(driver):
    with pytest.raises(StoragePreconditionFailed):
        driver.read_file("novels/kindred.txt", if_version="0" * 40)


def test_addresses_from_another_store_are_refused(driver, repository):
    with GitDriver(str(repository), "HEAD", uuid4()) as other:
        address = other.parse_object_address("novels/kindred.txt")
        with pytest.raises(StorageInvalidAddress):
            driver.stat(address)


def test_a_closed_driver_and_a_missing_repository(driver, tmp_path):
    driver.close()
    with pytest.raises(StorageUnavailable):
        driver.read_file("novels/kindred.txt")
    with pytest.raises(StorageUnavailable):
        GitDriver(str(tmp_path / "nowhere"), "HEAD", uuid4()).startup()
```

`StorageDriverBase` supplies everything else: `read_file`, `file_exists`, `compute_digest`
and so on are built from the methods above.

## The rules that keep files safe

**Addresses.** An address belongs to one driver. `ScopedDriverObjectAddressChecker`
refuses one from elsewhere, so check every address you are given. Return the same text
for the same object every time, because LiuXin stores it. Refuse paths that could escape
the place you serve.

**Errors.** Callers act on the kind of error, so choose carefully:

| Raise | When |
| --- | --- |
| `StorageNotFound` | You looked, and the object isn't there |
| `StorageUnavailable` | You couldn't look, for example because the network is down |
| `StoragePermissionDenied`, `StorageAuthenticationFailed` | Access was refused |
| `StorageAlreadyExists` | A create would overwrite something |
| `StoragePreconditionFailed` | The object isn't the version the caller expected |
| `StorageUnsupportedOperation` | You don't offer this |

Never report "not found" when you couldn't check. LiuXin may conclude that a book is lost.

**Capabilities.** Claim only what always works. LiuXin plans around these flags:

- `enumeration=COMPLETE` promises that a listing misses nothing. Say `PARTIAL` or
  `UNAVAILABLE` if you aren't sure.
- `atomic_publish` promises that nobody sees a half-written object.
- `stat_digest_authoritative` promises that a digest from `stat` matches the bytes.

**Starting.** Creating a driver must not connect to anything. `startup` does that, and may
be called twice. `status` reports what you already know; `probe` checks again.

## Add writing

Set the matching capability and add the method. You don't need a different base class.

| Method | Capability |
| --- | --- |
| `begin_write` | `create`, `replace` |
| `delete` | `delete`, `conditional_delete` |
| `allocate_object_address` | `object_address_allocation` |
| `native_copy`, `native_move`, `native_digest` | the flags of the same names |

`begin_write` returns a *session*. The caller writes to it and then calls `commit` or
`abort`:

- Keep the data out of sight until `commit`. Write to a temporary name and rename it, or
  use the service's own multi-part upload.
- Check `expected_size` and `expected_digest` in `commit`, before publishing.
- With `WriteMode.CREATE_ONLY`, fail if something is already there, even if it appeared
  after you started.
- Leaving the session without a commit must discard the data. `abort` can be called more
  than once.
- If `commit` fails and you can't tell whether the object was published, say so in the
  error. Don't guess.

`help(LiuXin_alpha_plugins.api.storage.drivers.WritableStorageDriverAPI)` has the full
contract. LiuXin's in-memory driver, `LiuXin_alpha.storage.drivers.memory`, is a short
one to learn from.

## Connect it to LiuXin

This part imports LiuXin, so keep it in a separate module from the driver. The adapter
needs the Store's configuration and your driver:

`git_store.py`:

```python
# Inside LiuXin
from git_storage import GitDriver

from LiuXin_alpha.storage.api.store_api.driver_backed_api import DriverBackedStoreAPI
from LiuXin_alpha_plugins.api.storage.stores import StorageBackendDescriptor


class GitStore(DriverBackedStoreAPI):
    """A Git commit as a read-only Store."""

    def __init__(self, configuration, context):
        self._configuration = configuration
        options = dict(configuration.backend_options)
        self._git_driver = GitDriver(
            configuration.store_root_uri,
            options.get("revision", "HEAD"),
            configuration.store_uuid,
        )

    @property
    def configuration(self):
        return self._configuration

    @property
    def _driver(self):
        return self._git_driver


BACKEND = StorageBackendDescriptor(
    kind="example_git",
    label="Git repository (read-only)",
    builder=GitStore,
    read_only_default=True,
    location_type="dir",
)
```

Give the driver the Store's UUID, as here. The adapter refuses addresses that carry
another one.

Then register the backend before LiuXin opens the library, in every process that uses
it. Registering the same name twice is an error.

```python
# Inside LiuXin
from git_store import BACKEND

from LiuXin_alpha.storage.api import StoreConfiguration
from LiuXin_alpha.storage.utils.backend_registry import DEFAULT_BACKEND_REGISTRY

DEFAULT_BACKEND_REGISTRY.register(BACKEND)

configuration = StoreConfiguration.for_backend(
    "Old scans", "example_git", ".", read_only=True, options={"revision": "HEAD"}
)
store = DEFAULT_BACKEND_REGISTRY.build(configuration)
store.startup()
for location in store.iter_locations():
    print(location.key, store.file_size(location))
store.close()
```

Options are saved with the Store, so they must be plain values and never credentials.
Take a ready-made client from `context.client_for(kind)` when you need one that is
already signed in.

## See also

- [Plugin authoring API](../api.md#storage-and-database-ownership): who owns what.
- `examples/contracts` in this repository has a Store written without the adapter.
