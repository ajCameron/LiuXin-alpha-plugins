# Job handlers: long work in the background

> **PRE-ALPHA — EXPERIMENTAL SOFTWARE.** This is not suitable for production use or
> irreplaceable data, and interfaces may change before 0.3.

A job handler does work that takes a while, such as checking every file in a Store. The
job is written down first, so it survives a restart, and people can watch its progress and
cancel it.

**Status:** stable contract, but LiuXin's own worker only runs its built-in jobs. You need
[a worker of your own](#run-it).

## A complete handler

This one calculates the SHA-256 of every file in a folder.

`checksum_job.py`:

```python
"""Calculate the checksum of every file in a folder."""

import hashlib
import json
from pathlib import Path
from typing import Any

from LiuXin_alpha_plugins.api.jobs import (
    JobOutcomeFailure,
    JobProgressUpdate,
    JobRunContext,
)
from LiuXin_alpha_plugins.jobs import JobHandlerBase


class ChecksumJob(JobHandlerBase):
    """Expect ``{"folder": "/path"}`` and return a checksum for each file."""

    job_kind = "example.checksums"

    def validate_payload(self, payload_json: str) -> None:
        payload = json.loads(payload_json)
        if not isinstance(payload, dict) or not isinstance(payload.get("folder"), str):
            raise ValueError("The payload needs a folder")

    def run(self, *, payload_json: str, run_context: JobRunContext) -> dict[str, Any]:
        folder = Path(json.loads(payload_json)["folder"])
        files = sorted(path for path in folder.rglob("*") if path.is_file())
        checksums: dict[str, str] = {}
        failed: list[str] = []
        for number, path in enumerate(files, start=1):
            run_context.raise_if_cancel_requested()
            name = path.relative_to(folder).as_posix()
            try:
                with path.open("rb") as stream:
                    checksums[name] = hashlib.file_digest(stream, "sha256").hexdigest()
            except OSError:
                failed.append(name)
            run_context.update_progress(
                JobProgressUpdate(number, len(files), "files", name)
            )
        receipt = {"checksums": checksums, "failed": failed}
        if failed:
            raise JobOutcomeFailure(f"{len(failed)} files could not be read", receipt)
        return receipt
```

`test_checksum_job.py`:

```python
import json
from types import SimpleNamespace

import pytest

from LiuXin_alpha_plugins.api.jobs import JobCancelled, JobRunContext
from checksum_job import ChecksumJob


class FakeLedger:
    """Record progress, and optionally ask the job to stop."""

    ledger_uuid = "test"

    def __init__(self, cancel=False):
        self.cancel = cancel
        self.progress = []

    def check_claim(self, job_run_id, **claim):
        return SimpleNamespace(cancel_requested=self.cancel)

    def update_progress(self, job_run_id, update, **claim):
        self.progress.append(update)


def run(folder, ledger):
    payload = json.dumps({"folder": str(folder)})
    handler = ChecksumJob()
    handler.validate_payload(payload)
    context = JobRunContext(ledger, 1, 1, "worker", 0, "token")
    return handler.run(payload_json=payload, run_context=context)


def test_checksums_and_progress(tmp_path):
    (tmp_path / "a.txt").write_bytes(b"abc")
    ledger = FakeLedger()
    receipt = run(tmp_path, ledger)
    assert receipt["checksums"]["a.txt"].startswith("ba7816bf")
    assert ledger.progress[-1].progress_current == 1
    json.dumps(receipt, allow_nan=False)


def test_it_stops_when_asked(tmp_path):
    (tmp_path / "a.txt").write_bytes(b"abc")
    with pytest.raises(JobCancelled):
        run(tmp_path, FakeLedger(cancel=True))


@pytest.mark.parametrize("payload", ["[]", "{}", '{"folder": 3}', "nonsense"])
def test_bad_payloads_are_refused(payload):
    with pytest.raises(ValueError):
        ChecksumJob().validate_payload(payload)
```

## The payload

The payload is JSON text, saved when the job is created. It must hold everything the job
needs, because the program that runs it may start much later.

- Put in IDs and settings, never open files, connections or passwords.
- Check it in `validate_payload`, which must not change anything.
- Choose a `job_kind` that starts with a name of yours. It is stored with every job, so
  don't rename it.

## Ending a job

| What happened | Do this | Recorded as |
| --- | --- | --- |
| It worked | Return a receipt | Succeeded |
| Someone cancelled it | `raise_if_cancel_requested()` raises for you | Cancelled |
| Time ran out | The same call raises | Timed out |
| It failed, but some work was done | Raise `JobOutcomeFailure` with a receipt | Failed, with the receipt |
| It failed | Raise any other exception | Failed |

A *receipt* is a dictionary describing what was done. It must be valid JSON, without NaN.

Cancelling doesn't interrupt your code. It only takes effect when you call
`raise_if_cancel_requested()`, so call it often, at points where stopping is safe.

## Running twice

By default a job that was interrupted waits for a person to decide. If it is safe to
repeat, say so:

- Return True from `can_resume`, and set `guarded_execution = True`. Only do this if doing
  the work again can't duplicate or damage anything.
- Return a name from `execution_key` for something that only one job may touch at a time,
  such as a Store's ID. Jobs with the same key never overlap.
- Return a reason from `admission_reason` to make a job wait, for example until a drive is
  connected. It's asked again later, so it must be quick.

If `JobLeaseLost` is raised, another worker may have taken over. Let it through; don't
catch it and carry on.

## Run it

```python
# Inside LiuXin
import json

from checksum_job import ChecksumJob

from LiuXin_alpha.jobs.handler_api import JobHandlerRegistry
from LiuXin_alpha.jobs.models import JobDefinition
from LiuXin_alpha.jobs.repository import JobRepository
from LiuXin_alpha.jobs.worker import JobWorker

repository = JobRepository("my-jobs.sqlite")
run = repository.submit_job(
    JobDefinition(
        job_kind=ChecksumJob.job_kind,
        job_name="Check the old scans",
        payload_json=json.dumps({"folder": "."}),
    ),
    request_key="old-scans-1",
)

handlers = JobHandlerRegistry()
handlers.register(ChecksumJob())
JobWorker(repository=repository, handlers=handlers).run_once()

finished = repository.get_run(run.job_run_id)
print(finished.state, finished.result_json)
```

Use a job file of your own, as here. LiuXin's worker takes any job from its own file, and
fails those whose kind it doesn't know.

`request_key` identifies the request: submitting the same key again returns the first job
and doesn't start a second.
