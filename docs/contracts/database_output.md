# Database output

> **PRE-ALPHA — EXPERIMENTAL SOFTWARE.** Contract revision 3 is not host integration.
> These contracts are not suitable for production use or irreplaceable data.
> Use disposable data. Signatures can change within 0.2.x.

## database-output

Host status: `not-integrated`.

`DBOutputPlugin[SourceT]` declares a `DBOutputFormat` and implements
`export(source, sink, options, context)`. Its result reports format, bytes written,
backend and source view. The first example format is SQLite SQL text, UTF-8 with
a newline between complete supplied statements. A binary SQLite backup and a
book catalogue are different output families.

`DumpSource` is a borrowed snapshot session. Its `SQLStatementIterator` is owned
by the exporter and must be closed after exhaustion, cancellation or failure.
The exporter must not close, commit or roll back the source session or close the
borrowed binary sink. Short writes must be completed; zero progress is a failure.
Unsupported backends/formats are rejected before writing.

The source explicitly identifies a committed snapshot or a caller snapshot. The
SDK does not obtain either. The future host must acquire a consistent source view,
stage output, enforce collision policy and publish the completed file. A failed
stream write can leave partial bytes. Export completion is not publication.

The example consumes pre-supplied SQL statements and restores them into a
disposable in-memory database. It does not dump a live application database,
implement snapshot isolation or promise coverage of attached databases.

```python
from liuxin_api_example.contract_walkthrough import run

run("database-output")
```

Run directly with `python -m liuxin_api_example.contract_walkthrough database-output`.

Contract definitions include reStructuredText documentation for every field and
callback. Import the module and use `help()` for exact signatures and ownership.
These examples run from the separately installed example distribution with no
LiuXin-alpha, calibre, GUI toolkit, network service or device attached.

Promotion requirement: Implement host snapshot admission, staged publication and SQLite restore tests against real database drivers.

[Experimental catalogue](../contracts.md) · [Tier overview](../plugin-tiers.md)

Revision 2 signatures: [database_output](../../src/LiuXin_alpha_plugins/api/database/output.py).
