# SDK releases

> **PRE-ALPHA — EXPERIMENTAL SOFTWARE**
>
> This SDK is under active development and is not suitable for production use.
> Do not use it with irreplaceable data. Test integrations in isolated environments
> with disposable copies. Bugs and incomplete functionality are expected. Public
> interfaces may change between minor releases.

## Current publication status

The current checkout is `0.2.0a1`, a TestPyPI rehearsal of `0.2.0`, with imports under
`LiuXin_alpha_plugins`.
Version `0.1.0`, using `liuxin_alpha_plugins`, is published and verified on
[TestPyPI](https://test.pypi.org/project/liuxin-alpha-plugins/0.1.0/). Its artifacts
and tag are unchanged; the rename has not been published to either index.
On 2026-12-06 the maintainer deferred production PyPI publication until the SDK
is further along. No production upload occurred. Keep using local SDK wheels
for application development; the README also documents isolated TestPyPI evaluation.

The [existing release run](https://github.com/ajCameron/LiuXin-alpha-plugins/actions/runs/47682272467)
is stopped after a production publisher-configuration rejection. **Do not rerun
its failed jobs, repair the production publisher, or approve production deployment
while publication is deferred.** A new explicit maintainer decision is required
before using the production setup, publication and recovery steps below. The
existing tag and TestPyPI artifacts remain the record of the tested release.

Until then, releases go to TestPyPI only. `release.yml` takes a `target` input
that defaults to `testpypi`: such a run validates, publishes to TestPyPI and
verifies the downloads, and then stops. The PyPI, production verification and
GitHub release jobs run only when a maintainer dispatches with `target=pypi`.

## Release contract

The next distribution version is `0.2.0`, with the PyPI classifier
`Development Status :: 2 - Pre-Alpha`. Its version is not a production-readiness
claim. The import rename from 0.1.x requires migration as described in the
changelog. Preserve supported public contracts within `0.2.x`; later breaking
public changes require `0.3.0` and migration notes. Keep Python >=3.14, no runtime
dependencies, and the application's `>=0.2.0,<0.3` constraint.

The manually dispatched `release.yml` workflow accepts only `v<VERSION>` tags
whose commit is on `main` and whose version matches `pyproject.toml`. A
`target=pypi` run needs a final version such as `0.2.0`. A TestPyPI rehearsal
(the default) also accepts `a`, `b` and `rc` pre-releases such as `0.2.0a1`.
Index filenames can never be reused, so rehearse with pre-releases and keep each
final version for the build that goes to production. Ordinary
pushes, pull requests and SDK-check dispatches cannot publish. A GitHub release
is marked pre-release to make the development status visible there; the Python
distribution uses the version declared in `pyproject.toml`.

## One-time account setup

The repository is `ajCameron/LiuXin-alpha-plugins`. A maintainer needs GitHub
administration access and verified PyPI and TestPyPI accounts with two-factor
authentication. TestPyPI uses a separate account. Never put credentials in a
file, workflow argument, issue, or chat.

1. Check `liuxin-alpha-plugins` on both indexes. If already owned by this project,
   add a publisher to that project. If absent, register a pending publisher.
   An unrelated owner requires resolving the name before any release.
2. Create GitHub environments `testpypi` and `pypi`. Restrict both to release
   tags matching `v*`; require approval by `ajCameron` for `pypi`. Permit that
   maintainer to approve their own manually initiated run so a solo release can
   proceed. Use the normal reviewer approval instead of bypassing protection.
3. Configure the following publishers in the respective account settings:

| Setting | TestPyPI | PyPI |
| --- | --- | --- |
| Project | `liuxin-alpha-plugins` | `liuxin-alpha-plugins` |
| Owner | `ajCameron` | `ajCameron` |
| Repository | `LiuXin-alpha-plugins` | `LiuXin-alpha-plugins` |
| Workflow filename | `release.yml` | `release.yml` |
| Environment | `testpypi` | `pypi` |

Use [TestPyPI publishing settings](https://test.pypi.org/manage/account/publishing/)
and [PyPI publishing settings](https://pypi.org/manage/account/publishing/).
Pending publishers create projects on first upload; they do not reserve names.
See [PyPI's setup guide](https://docs.pypi.org/trusted-publishers/creating-a-project-through-oidc/).
The workflows use short-lived OIDC credentials and automatic publisher attestations.

## Prepare and validate

Use a fresh Python 3.14 environment. The old application checkout's Python 3.12
environment is unsuitable. Install `.[test,quality,release]`, run Ruff,
format-check, Basedpyright and `scripts/check_boundaries.py`, then:

```sh
python -m build --outdir release/dist
python -m twine check --strict release/dist/*
python scripts/release_checks.py artifacts --dist release/dist --evidence release
python scripts/test_artifacts.py --dist release/dist
```

Use an empty output directory for each candidate. `build` creates the wheel from
the sdist. Artifact checks compare their source bytes, metadata, pre-alpha
warnings, typing marker and licenses. The sdist includes documentation, tests and
validation scripts. Wheel tests run in a fresh environment outside the checkout,
with no application installed. Test tooling comes from normal PyPI; the SDK
itself is installed only from the exact wheel being verified.

Before tagging, test the candidate wheel with the application's compatibility
suite and standalone independent-provider checks, including any public import
migration. Preserve the application data submodule and unrelated stashes.

## Publish

1. Merge the reviewed candidate into `main`; confirm SDK checks pass.
2. Create and push the matching annotated tag, for example `v0.2.0a1` for a
   rehearsal or `v0.2.0` for production. Do not move a release tag. Dispatch
   `release.yml` **on that tag**. A rehearsal publishes to TestPyPI only:

   ```sh
   gh workflow run release.yml --repo ajCameron/LiuXin-alpha-plugins --ref v0.2.0a1
   ```

   Production needs a final version and the explicit target:

   ```sh
   gh workflow run release.yml --repo ajCameron/LiuXin-alpha-plugins --ref v0.2.0 -f target=pypi
   ```

3. The workflow repeats validation and retains `sdk-distributions` for 90 days.
   The bundle contains `dist/`, `SHA256SUMS`, and `release.json` with the exact
   commit, version and file hashes. Each publisher verifies these hashes and
   uploads that bundle without rebuilding.
4. TestPyPI publication is followed by downloads from TestPyPI's own API and
   file host, hash comparisons, clean installation and the full SDK tests.
   Inspect the rendered TestPyPI page and confirm the prominent warning and
   working documentation links. A rehearsal ends here; on a `target=pypi` run,
   do this before approving the production environment.
5. The designated maintainer approves `pypi` in GitHub. Production uses the same
   tested artifacts and repeats the index download/install checks. The workflow
   then creates a visibly pre-alpha GitHub release with the distributions and
   evidence attached. Inspect the production PyPI warning and links too.

No `--extra-index-url` is used for the rehearsal: TestPyPI supplies only the SDK
downloads, while normal PyPI supplies test tooling. Post-upload checks retry
transient HTTP errors for a bounded interval and fail closed on hash conflicts.

## Recovery

- Validation failure publishes nothing. Fix the candidate and rerun checks.
- If publication or verification fails transiently, use **Re-run failed jobs**
  on the same workflow run so the original artifacts are retained. Existing
  index files must match both expected and downloaded hashes before upload retries
  may skip them. A conflicting or yanked release stops the workflow.
- Never rebuild and replace an uploaded filename. If candidate contents change
  after a TestPyPI upload, advance the version (for example to `0.2.1`) and create
  a new tag, even if production has not yet received the previous version.
- If production verification discovers a defective release, the maintainer yanks
  it with an explanatory reason and publishes a corrected new version. Retain
  the original evidence and document the defect in the changelog.
- If GitHub release asset upload partially succeeds, keep the existing assets;
  compare them with the retained bundle and upload only missing files. Do not
  overwrite release assets with a new build.

After successful publication, update the application's SDK commit pin to the
released commit and its setup documentation to use normal PyPI dependency
resolution. Retain the sibling-checkout build route for coordinated unreleased
development. Record the release URL, commit, hashes and completed checks in the
application working-memory handoff. Runtime features and unrelated plugin
roadmap work belong to later releases.
