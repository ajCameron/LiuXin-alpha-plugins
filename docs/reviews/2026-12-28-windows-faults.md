# Two faults on Windows

> **PRE-ALPHA — EXPERIMENTAL SOFTWARE.** These are notes, not API guarantees. The SDK is
> not suitable for production use or irreplaceable data. Use disposable data.

Found while running LiuXin-alpha's end-to-end script on Windows
([host PR 267](https://github.com/ajCameron/LiuXin-alpha/pull/267)). Both are still in the
SDK at `ad5257e`. This repository's CI runs only on Ubuntu, so it can't show either.

## A Provider index can't be finished

`build_index` in `src/LiuXin_alpha_plugins/providers/index.py` opens the finished file with
`open(name, "rb")` and passes it to `os.fsync`. Windows refuses to flush a file that was
opened only for reading, so the call raises `OSError` and the index is deleted.

- **Effect:** no Provider which builds a local index can finish it on Windows. The host's
  `End to End` workflow leaves out its `provider` stage there for this reason.
- **Suggested fix:** open the file with `"r+b"`, which can be flushed on every system.

## A Windows path is taken for a web address

`_filesystem_root_uri` in `src/LiuXin_alpha_plugins/api/storage/configuration.py` passes a
plain string to `urlparse`, which reads a drive letter as a scheme:

```python
StoreConfiguration.filesystem("Books", "C:\\Library")
# ValueError: filesystem Store root must be a local path or file URI.
```

- **Effect:** a Store can't be set up from a Windows path given as text. It is easy to miss
  on Linux, where nobody passes one, but it fails there in the same way.
- **Until it is fixed:** pass a `Path` or a `file:` URI. Both skip that check.
- **Suggested fix:** treat a one-letter scheme as a drive. The function's docstring describes
  the present behaviour, so it needs changing too.

## Once both are fixed

- Add a Windows job to `.github/workflows/tests.yml`, so that the next one shows up here.
- In LiuXin-alpha, move the pinned SDK to the fixed revision and stop leaving out `provider`
  in `.github/workflows/end-to-end.yml`.

No Windows installation is planned soon (28 December 2026), so neither is urgent.
