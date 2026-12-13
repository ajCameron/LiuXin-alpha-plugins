# SDK review after the calibre porting batch

> **PRE-ALPHA — EXPERIMENTAL SOFTWARE.** This is a review with proposals, not
> implemented API guarantees. The SDK is not suitable for production use or
> irreplaceable data.
> SDK 0.2.0 remains unreleased, at contract revision 3. Use disposable data.
> Proposed names below are design sketches. This review changes no runtime API.

Reviewed 10 December 2026 against the current SDK, LiuXin host and calibre-ports
working trees. Sibling-repository links assume the adjacent development checkouts.
The [machine-readable evidence](2026-12-10-porting-feedback.json) records checks,
source hashes and reproducible observations; Git HEAD alone does not identify these
dirty working trees.

The SDK has broad family coverage. The strongest next step is to make repeated
port behavior explicit: invocation services, partial updates, publication receipts,
diagnostic completeness and query support. Preserve the dependency-free contracts,
detached metadata values and explicit host ownership. Avoid another round of base
classes without a demonstrated second consumer.

The porting session validated **49 selected plugin subsets**, with three support
packages and 1,331 offline tests. That is earlier session evidence, not a fresh run
of those tests for this review. The twenty additional source probes had 8 sample
successes, 10 failures and 2 untested services. GUI registration, physical devices,
full calibre parity and service-wide availability are not established.

## What is already useful and should be retained

- `InvocationContext`, scoped preferences and `RecordReference` give operations
  explicit lifetime and identity boundaries.
- `LibraryMutations` and `MutationReceipt` already describe replay and retained
  effects. `JobRunContext` already has lease, deadline and progress semantics.
- `CalibreFields` and `WEMIFields` freeze JSON-shaped metadata; `CoverImage` keeps
  binary images outside those fields.
- Store `WriteSessionAPI` already separates staging, validation and commit and
  advertises atomic publication capability. New artifact services should align
  with it without treating a local path as a Store `Location`.
- `providers.http.HttpClient` already implements bounded GET access, response
  cleanup and checked redirects. Its response/error policy differs from source
  transport; compare and adapt existing helpers before creating a third client.
- The SDK imports independently of LiuXin, Qt, Pillow, lxml and network access.
  XML/image engines, process supervision, transactions and application assembly
  should remain in the host or an optional runtime support distribution.

## Confirmed findings

| ID | Finding and consequence | Owning change |
| --- | --- | --- |
| R01 | `SourceQuery.identifiers` retains the caller's mutable dictionary. A later caller edit changes supposedly captured lookup intent. `SourceMatch` accepts NaN despite documenting a finite rank. | SDK value validation and detached copies; test both direct construction and host admission. |
| R02 | `CalibreFields` validates JSON shape but cycles currently raise `RecursionError`; it provides no explicit untrusted-input depth/work budget. | SDK cycle diagnostics; optional bounded validation at ingestion boundaries. Do not silently impose arbitrary new limits on existing valid metadata. |
| R03 | `ProviderContext` has options/log/report/workspace but no typed invocation service. Four inspected file ports carry `check_cancelled` inside `options`; KePub Writer also carries a `CoverImage` there. | Additive format execution and metadata/cover capabilities, with host adapters. |
| R04 | A writer advertises output formats, but not supported fields, clear/merge semantics or cover operations. `CalibreFields` is used for both observations and write intent. | Typed patch and writable-field declarations; preserve existing reader/writer APIs during migration. |
| R05 | Source metadata uses inconsistent units: Goodreads supplies five-point ratings and doubles them in its host adapter; metadata-support normalizes to ten before constructing its fields. Both use `CalibreFields`. Partial dates and description markup also need declared meaning. | Document an explicit source-value convention or envelope, migrate both producers/adapters together, and preserve raw observations. |
| R06 | `FileProcessResult(path, replaced)`, conversion target paths and operation-specific receipt dictionaries cannot describe all resource-bearing outputs, publication modes or retained effects consistently. | Optional artifact descriptions/publication contracts and host services, building on existing storage and receipt semantics. |
| R07 | Source results are sequences; diagnostics are mostly logs/strings. Quality Check and OPF Helper need explicit not-run, incomplete and completed scopes. An empty result does not establish a completed negative check. | Shared structured diagnostic values plus optional report-bearing capabilities. |
| R08 | Sources cannot passively declare accepted identifier/query shapes. `SourceTransport.open(url, timeout=...)` cannot express the archived POST searches or final/redirect URL evidence. | Query capability declarations and an optional request-capable transport; retain the current GET interface. |
| R09 | SDK guides still say there is no Core adapter or live source port. The coverage checker also requires new-design families to remain `not-integrated`, so changing that label alone would break the audit. | Separate contract origin, built-in host support, external adapter evidence and live validation; derive status summaries from one evidence source. |
| R10 | RST syntax checks pass, but some extracted docstrings remain misleading boilerplate. For example, `JobHandlerAPI.run` returns a dictionary while its return prose says None, and examples point to tests in the host repository without identifying it. | Targeted semantic documentation cleanup and executable SDK-only examples; retain RST. |

R01/R02 were reproduced against the installed SDK after verifying that its source
payloads match this checkout. The frozen dataclass annotation alone does not detach
contained mappings or enforce numerical invariants. Validation still belongs at
untyped host boundaries too; constructor checks do not establish plugin conformance.

Evidence: [source values](../../src/LiuXin_alpha_plugins/api/metadata_sources.py),
[metadata values/writers](../../src/LiuXin_alpha_plugins/api/formats/metadata.py),
[format context](../../src/LiuXin_alpha_plugins/api/formats/base.py),
[file result](../../src/LiuXin_alpha_plugins/api/file_hooks.py),
[jobs](../../src/LiuXin_alpha_plugins/api/jobs/contracts.py),
[coverage checker](../../scripts/check_contract_coverage.py),
[tier guide](../plugin-tiers.md), and the
[porting lessons](../../../LiuXin-alpha-calibre-plugin-ports/dev-docs/lessons-learned.md).

## Proposed extensions and acceptance checks

### 1. A typed format invocation service

Add an optional keyword-only `invocation` field to `ProviderContext`, using the
existing `InvocationContext`. Preserve the four existing positional arguments.
Define how its workspace relates to `work_dir`, and how adapters behave when older
callers supply no invocation. Absence must not be presented as enforced cancellation
or a deadline. Keep user settings separate from callbacks and service objects.

Migrate KePub Input and MP3 metadata first, then RIS and writer/converter adapters.
Require cancellation before access and before publication, retirement rejection,
scratch cleanup and unchanged borrowed inputs. Retain the old option callback only
as an explicitly deprecated adapter path with a defined precedence rule.

Do not add mandatory methods to `InvocationContext` for budgets or worker execution:
that would break existing structural implementations. Later optional services can
expose those capabilities.

### 2. Explicit metadata patches and cover writing

Provisional values: `MetadataPatch`, `MetadataWriteCapabilities` and a separate
`CoverWriter` capability. A patch needs an explicit field identity, set/clear intent
and replacement/merge policy; an omitted operation means preserve. Empty string,
empty list, null and zero must remain distinguishable. Reading a book must not
implicitly authorize writing every observed field back.

Declare supported fields and operations before invocation. Report unsupported and
protected fields explicitly. Preserve WEMI level identity; start with a well-tested
Calibre-field patch path rather than silently translating arbitrary WEMI edits.
Cover preserve/replace/remove is a separate operation, with unsupported removal
reported rather than inferred from a null metadata field.

The first reusable implementation should extract the selective OPF writer and saved
verification into a shared host service. Today Clean Metadata imports CSV Update
Metadata, which imports KePub Writer. Removing that plugin-to-plugin dependency
chain is worthwhile, but lxml, OPF readers and image codecs do not belong in the SDK.

Use KePub Writer and CSV Update Metadata as initial consumers; then migrate Clean
Metadata, Clean Comments and Extended Metadata as their policies permit. Preserve
OPF 2/3 behavior, repeated-value ambiguity refusal, refinements, protected package
identity, non-series collections and unchanged resources. Tests must reopen the
saved book. Cover tests need conflicts, missing covers, encrypted resources and
failed conversion without successful publication. A second non-EPUB format such as
comic metadata should review the generic patch design before it is called stable.

### 3. Artifact descriptions and publication receipts

Provisional values: `Artifact`, `ArtifactSet`, `ArtifactReference` and
`PublicationReceipt`. Describe the entry point, media types, hashes, source revision,
relative references and lifetime. Distinguish invocation-owned staging from caller
input, externally referenced content and published output.

An optional host publisher should declare exclusive-create versus replacement,
preconditions, metadata/permission preservation and the atomicity unit. Do not promise
atomic publication across arbitrary filesystems or independently published files.
Use a packaged artifact or explicit staged-directory policy where suitable; otherwise
report partial effects. Reuse Store staged writes when the destination is a Store.

The successful commit boundary returns a receipt without a subsequent cancellation
check turning it into apparent failure. Durable jobs need receipt recovery/replay
semantics as well; a file hash alone is not a durable completion record.

Initial consumers: CSV batch ZIP output, TextDiff reports and Markdown resources;
Audio M3U and OPF export exercise location-dependent references. Verify collisions,
late cancellation, publication failure, missing referenced resources, preserved inputs
and accurately scoped permission guarantees. Reuse `MutationReceipt` for mutation
outcomes without making file generation imply catalogue insertion.

### 4. Diagnostics and inspection completeness

Provisional values: `Diagnostic`, `CheckOutcome` and `InspectionReport`. Keep
applicability, execution/completeness, severity and findings separate. Suggested
execution states include not-run, refused, incomplete and completed; finding counts
and severity are separate dimensions. Include stable codes, affected resources and
bounded detached details.

Keep `ConversionReport` and its fidelity events; define an adapter or common small
diagnostic value rather than replacing conversion reporting with another large
result hierarchy. Add optional source reports for unsupported queries, no match,
partial success and total failure. A source result with useful matches plus failed
details must remain useful and diagnosable.

Quality Check and OPF Helper provide two real consumers. Tests should distinguish
admission refusal from a completed check with no issues, preserve incomplete base-URI
or external-reference coverage, and never equate a result with schema certification.
A shared EPUB resolver should return typed local/external/unsafe/missing/unsupported
outcomes; it remains a host EPUB service, not a generic URL resolver in the SDK.

### 5. Source query capabilities, transport and metadata meaning

Provisional `SourceCapabilities` should describe supported identifier schemes,
query combinations, lookup/search and cover-only behavior before instantiation or
network access. Unsupported input must be distinct from a successful empty lookup,
HTTP absence, parse failure, access denial and cancellation.

An optional request-capable transport can accept an immutable request value with
method, headers and bounded body, and expose final URL/redirect evidence. Origin,
credential, retry and deadline authority remains host-owned; a plugin request cannot
expand that authority. Retain `SourceTransport.open` for existing GET consumers.
The existing Provider HTTP helper raises on error statuses whereas SourceResponse
exposes them, so it is not a drop-in implementation without an explicit adapter.

Use NASA/Evrit for the POST design and two existing GET sources for compatibility.
Test exact request shapes, pre-request redirect refusal, bounded body reads,
cancellation and closing error responses. Current failed live endpoints remain
failed until independently revalidated; supporting POST alone does not repair them.

Specify rating scale, date precision, text/HTML representation, language vocabulary
and edition/source evidence separately from ranking. Preserve observations before
normalization. A 4.2/5 rating should become 8.4/10 exactly once; a year-only date
should not become a claimed exact date. Migrate Goodreads and metadata-support
together so a new convention cannot silently double an already normalized value.

### 6. Optional bounded execution and reusable conformance checks

Invocation-wide work budgets should name units such as bytes, XML nodes, references,
dictionary operations and image pixels. Limit values are detached policy; meters
and enforcement are borrowed runtime services. Distinguish a cooperative checkpoint,
a per-request timeout and a worker-enforced deadline.

TextDiff demonstrates a real need for an owned worker. Build on `JobHandlerAPI`,
`JobRunContext` and submission contracts, with an optional worker capability for
approved installed entry points and bounded request/results. Do not standardize
arbitrary shell execution or claim hard limits where a platform cannot enforce them.
Tests should require cancellation/timeout cleanup and reaping, no child after
retirement, explicit platform limits and no reuse of a live context in a worker.

Provide an optional development conformance harness that accepts host service
factories. Run identical lifetime, response closure, cancellation, publication and
invalid-value cases against fixtures and at least two real consumers. Keep pytest
and other harness dependencies out of runtime requirements. Installed artifact
identity remains part of the evidence; import-only tests cannot establish behavior.

## Host work that must accompany the SDK work

These are existing runtime issues, not reasons to add more abstract plugin bases:

1. **Hook chaining and failure policy.** `_run_filetype_plugins` calls every hook with
   the original path, catches exceptions without a typed failure result, and copies
   postprocess output non-atomically. A direct reproduction of the current function
   shows the second hook receiving the original path. Fix chaining and define the
   host's failure/atomic publication policy, then test through real dispatch.
2. **Owned registration handles.** Core command registration replaces routes and
   returns None, with no public unregister operation. The port Binding retires and
   drains callbacks but leaves an inert route. Add collision policy, generation-aware
   removal and draining in Core; align with the existing `ActionRegistration` contract.
3. **JPEG parsing.** `jpeg_dimensions` still calls `ord(marker[0])` on a bytes index.
   The current function raises TypeError on a JPEG marker probe. Repair and test
   the host parser, then remove the ports' PNG workaround after real cover validation.
4. **Reusable runtime services.** Consolidate OPF patching, source/context/cache
   adapters, bounded archive parsing, reference resolution, selected-file snapshots
   and cover selection in their host domains. Retain explicit format and lifetime
   policies instead of moving provisional port code wholesale into the SDK.

Source: [hook dispatcher](../../../LiuXin-alpha/src/LiuXin_alpha/file_formats/plugin_runtime.py),
[Core registration](../../../LiuXin-alpha/src/LiuXin_alpha/core/runtime.py),
[JPEG parser](../../../LiuXin-alpha/src/LiuXin_alpha/utils/image_tools/imghdr.py),
[port binding](../../../LiuXin-alpha-calibre-plugin-ports/ports/library-support/src/LiuXin_alpha_calibre_ports/library_support/host.py),
[selective patch helper](../../../LiuXin-alpha-calibre-plugin-ports/ports/csv-update-metadata/src/LiuXin_alpha_calibre_ports/csv_update_metadata/metadata.py).
The hook/JPEG probes execute the exact extracted source functions with isolated
dependencies. They are reproductions, not new end-to-end host integration tests.

## Delivery order and compatibility

| Batch | Deliverable | Exit evidence |
| --- | --- | --- |
| 1 | Harden SourceQuery/SourceMatch and cyclic metadata diagnostics; clarify metadata units and maturity/compatibility docs; add optional ProviderContext invocation. | Preserve existing construction/callbacks, add meaningful invalid-input tests, migrate two format ports and exercise their installed-host lifetime cases. |
| 2 | Typed patch/capability declarations and optional cover writing; extract shared host OPF service. | KePub Writer and CSV preserve existing saved-output tests; Clean Metadata no longer imports another plugin's private writer helpers. |
| 3 | Artifact/receipt and diagnostic values with initial host adapters. | Two independent consumers for each capability; cancellation-after-commit and incomplete-inspection cases preserved. |
| 4 | Source query/transport extensions and common source runtime conformance. | Existing GET sources unchanged; POST/offline and redirect cases explicit; live evidence kept separate. |
| 5 | Aggregate budgets, owned workers and further plan/render values. | TextDiff and Chinese conversion supply independent budget consumers; platform enforcement and retirement are tested. |

Matching/transformation plans, cover font/layout evidence and multi-record citation
import are useful later extensions. Preserve their current local typed/structured
results until the shared services above expose a stable common need. An editor model
commit already differs from disk save in the existing API; keep that distinction.
`DBOutputPlugin` can reuse artifact publication and job services when its host is
implemented, without adding a second database snapshot/transaction API now.

Use additive optional protocols and keyword-only defaults for supported contracts.
Do not reinterpret existing `CalibreFields` silently, require all sources to implement
a new method, merge legacy conversion into native formats, or revive retired APIs.
Resolve the authoring guide's overly broad exception for all of `api`: maturity is
per contract family, since supported domains also live there. Preserve supported
0.2.x promises; genuinely breaking supported changes need 0.3.0 and migration notes.
Advance contract revision/evidence only with an implemented, documented change.
Production PyPI publication remains deferred.

## Validation performed for this review

- Installed SDK and example Python/JSON payloads match the checkout: 159 source files
  recorded. No SDK/host runtime source was changed by this review.
- 285 distinct SDK tests passed across the full baseline run and HTTP rerun. The
  initial run had 275 passes and 10 loopback socket setup errors under the sandbox;
  all 17 HTTP tests then passed with local sockets permitted (7 overlap the first run).
- Ruff lint passed; all 199 checked files were already formatted; basedpyright
  reported zero errors, warnings or notes.
- Import-boundary checks passed for 139 SDK modules; the contract audit checked
  27 families and 30 source bindings against the current host without importing it.
- Focused probes reproduced mutable query identifiers, NaN rank acceptance, cyclic
  metadata RecursionError, original-input hook chaining and the JPEG marker TypeError.

No port suite, live website probe, package publication or Git commit is implied by
these review checks. Existing working-tree changes were preserved.
