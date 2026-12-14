# Package scope

> **PRE-ALPHA — EXPERIMENTAL SOFTWARE**
>
> This SDK is under active development and is not suitable for production use.
> Do not use it with irreplaceable data. Test integrations in isolated environments
> with disposable copies. Bugs and incomplete functionality are expected. Public
> interfaces may change between minor releases.

Decided on 13 December 2026. This records what belongs in `liuxin-alpha-plugins`
and why it stays one distribution for now.

## Who the SDK is for

There are no outside plugin authors yet. The consumers are LiuXin-alpha itself
and this project's own plugin repositories: LiuXin-alpha-providers and the calibre
plugin ports. The SDK's job is to let those repositories share code without
importing the application. The compatibility promises in
[stability levels](stability.md) are, for now, promises the project makes to itself.

## One package: contracts and helpers

`liuxin-alpha-plugins` holds both the plugin contracts (protocols, bases, values and
errors) and plugin-agnostic helpers: concrete code that plugins call, such as the
Provider HTTP client, paging, the registry and the storage helpers.

A helper belongs here when the host and a plugin repository, or two plugin
repositories, use it or are about to. It does not have to be a contract; an
implementation shared by two consumers is reason enough.

We are **not** splitting the SDK into a contracts-only `-api` distribution plus an
implementation distribution, or into per-family distributions such as `-conversion`.
Families share core types (invocation contexts, preferences, `formats.base`, storage
models), so per-family packages would all depend on a common core and have to be
released in step.

Inside the package, `api` holds contracts only (decided 14 December 2026):
protocols, abstract classes, values, enums and errors. Default implementations
live in top-level domain modules (`storage`, `databases`, `formats`, `providers`,
`preferences`, `registry`, `jobs`, `maintenance`, `discovery`, `terminal`) as
`...Base` classes and public helper functions. `api` imports nothing from those
modules; a value's own validation helpers stay next to it as private functions,
and the domain module publishes the public name. `scripts/check_api_purity.py`
enforces this. See the [API catalogue](api.md#contracts-and-default-implementations).

## Rules that still apply

1. **No application imports.** If a helper needs LiuXin-alpha, it belongs in the
   host. `scripts/check_boundaries.py` rejects application imports, including
   deferred ones, in every module.
2. **Light to install by default.** The SDK has no required third-party runtime
   dependencies. A helper that needs a heavy library such as lxml or Pillow:
   - declares it in an optional extra named for the capability, for example
     `liuxin-alpha-plugins[xml]` or `[images]`;
   - imports it inside the functions that use it, never at module level. The
     boundary check imports every module without extras installed, so each module
     must import cleanly without them;
   - raises a clear error naming the extra when the library is missing.
3. **Every module declares `__stability__`.** New helpers usually start
   `experimental`; promote them once a second consumer relies on them.
4. **The host still owns the runtime.** Process supervision, transactions,
   persistence, plugin installation and application assembly stay in LiuXin-alpha.

## Consequences

- Helpers the [porting review](reviews/2026-12-10-porting-feedback.md) wanted shared
  can live here, behind extras: OPF patching, EPUB reference resolution, bounded
  archive parsing and cover selection. This supersedes the review's statement
  that XML and image engines stay in the host or a separate runtime distribution.
  The review's other ownership points stand.
- The first plugin repository to test this should be LiuXin-alpha-providers. Its
  packages import contracts through host paths today; apart from the calibre
  provider and Gutenberg's CLI, they need nothing from the host.

## When to revisit

Split into separate distributions only when something forces it:

- **a licence difference**, such as a permissively licensed contracts package. The
  seven calibre-derived modules listed in `COPYRIGHT` would have to stay out of it;
- **dependency weight**, when one family's dependencies burden every other user
  even with extras;
- **outside plugin authors**, who make a contracts-only package with a slower
  release cadence worth its version-matrix cost.

If a split happens, `liuxin-alpha-plugins` stays the name plugins depend on. New
distributions get suffixes (`-runtime`, `-conversion`) and their own import names,
such as `LiuXin_alpha_plugins_runtime`, so nobody's existing dependency silently
changes meaning.
