# Authoring plugins

> **PRE-ALPHA — EXPERIMENTAL SOFTWARE**
>
> This SDK is under active development and is not suitable for production use.
> Do not use it with irreplaceable data. Test integrations in isolated environments
> with disposable copies. Bugs and incomplete functionality are expected. Public
> interfaces may change between minor releases.

This page covers the SDK's own rules. To write a plugin, start with the
[plugin guides](guides/README.md).

## What belongs in the SDK

Contracts and plugin-agnostic helpers that the host and a plugin repository, or two
plugin repositories, share. There must be no application imports and no required
third-party dependencies; heavy libraries go behind optional extras and are imported
inside functions. See [package scope](package-scope.md).

`api` holds contracts only. Type your plugin against the `...API` classes there and
subclass the matching `...Base` class from the domain module (`storage`,
`databases`, `formats` and so on) for the default implementations.

## Public imports

New plugins should import contracts from `LiuXin_alpha_plugins.api` and default
implementations from the domain modules. The [API catalogue](api.md) covers every
supported authoring family, its resource ownership, examples and current
registration mechanism. The paths below hold helpers and implementations; where
they also name a contract, it is a re-export of the `api` definition.


| Module | Responsibility |
| --- | --- |
| `LiuXin_alpha_plugins.cli` | Re-exports `api.cli` |
| `LiuXin_alpha_plugins.preferences` | `CapturedPluginPreferences` and `PluginPreferencesClient`; re-exports the `api.preferences` values |
| `LiuXin_alpha_plugins.preferences.extensions` | Preference declarations from passive CLI contributions |
| `LiuXin_alpha_plugins.registry` | Immutable registrations, explicit discovery, snapshots, and attachments |
| `LiuXin_alpha_plugins.registry.extensions` | Extension discovery and binding (`ExtensionBinding`) |
| `LiuXin_alpha_plugins.registry.resources` | Resources owned by installed distributions |
| `LiuXin_alpha_plugins.providers.api` | Re-exports `api.providers`, plus `BaseProvider` |
| `LiuXin_alpha_plugins.providers.plugin` | Re-exports `ProviderPlugin` and `ProviderFactory` from `api.providers` |
| `LiuXin_alpha_plugins.providers` | `BaseProvider` (`providers.base`); HTTP, paging, JSON, remote-provider, index, snapshot, serialization, registry, and guarded-access helpers |
| `LiuXin_alpha_plugins.availability` | Bounded process-local lifecycle observations |
| `LiuXin_alpha_plugins.secret_references` | Literal credential-reference validation without secret resolution |

Declare `liuxin-alpha-plugins>=0.2.0,<0.3` in plugin runtime dependencies. Imports
perform no plugin discovery or application assembly. Discovery reads metadata
and manifests; loading implementations and opening Providers remain explicit.
Version 0.2.0 is unreleased and production PyPI publication remains deferred.
Use the local SDK wheel for these imports. The older TestPyPI 0.1.0 requires the
lowercase namespace; see the [installation guide](../README.md#installation).

## Host contracts

Providers continue to export specifications in the `liuxin.providers` entry-point
group. Factories own their resources through context managers. The optional
preference-aware factory receives a host-supplied captured preference client.
The SDK supplies contracts and helpers, not application configuration or loaders.

CLI extensions continue to declare `liuxin.cli.command.v1` in manifests exposed
through `liuxin.extensions`. A leaf command can request
`liuxin.cli.context.v1` and implement `run(args, context)`; legacy `run(args)`
handlers remain valid. The host supplies logging, paths, preferences, and
explicitly opened Core clients. The SDK cannot execute application commands by
itself. See the host's `examples/plugins/cli-context` package for a complete
manifest and handler, and `dev-docs/plugins/cli-execution-context.md` for execution
and preference-lifetime rules.

Manual contributions use the existing declarative extension mechanism. Catalog
assembly, rendering, and the built-in manual remain application responsibilities.

## Imports inside the SDK

SDK modules and the bundled examples use absolute imports only, such as
`from LiuXin_alpha_plugins.registry.models import PluginDescription`, never
`from .models import ...`. Ruff's `TID252` rule (`ban-relative-imports = "all"`)
enforces this in CI.

## Python docstrings

Use **reStructuredText** for Python docstrings throughout this SDK, including
experimental contracts, examples and support code. This follows LiuXin-alpha's Python
docstring convention. The README and documentation pages continue to use Markdown.

- Put opening and closing triple quotes on their own lines for multiline
  docstrings. Start with a concise summary and separate further prose with a blank
  line. Explain ownership, side effects and failure limits where relevant.
- Use `:param name:` in signature order, omitting implicit `self` and `cls`.
  Use the names of variadic arguments without stars. Follow parameter fields
  directly with `:return:`, including a description of `None` results; place
  meaningful `:raises ExceptionType:` fields afterward. Use `:ivar name:` for
  declaration attributes. Keep types in Python annotations.
- Leave two blank lines before the field list, indent field continuations,
  and write meaningful descriptions rather than empty placeholders. Do not use
  Google-style `Args:`/`Attributes:` sections or NumPy parameter tables.
- Use double backticks for inline literals. Use doctests in an `Example:` section
  or introduce a code block with `::` and a blank line. Mark examples requiring
  an external host with `# doctest: +SKIP`; related protocol hooks may share the
  class's runnable example and family guide. Do not put Markdown fences inside
  a Python docstring.

For example:

```python
def label(value: str, *, prefix: str = "Book") -> str:
    """
    Format a display label without changing the supplied value.

    Example:
        >>> label("Example")
        'Book: Example'


    :param value: Text to include in the label; no escaping is performed.
    :param prefix: Display prefix to place before the text.
    :return: A new label containing the prefix and value.
    """
    return f"{prefix}: {value}"
```

The test suite parses existing SDK, example, script and test docstrings as
reStructuredText and rejects malformed markup, incompatible sections and empty
fields. It also checks that every experimental hook documents its parameters and result,
and every experimental dataclass documents its declared attributes. Sphinx Python
references are accepted syntactically; reference targets are not resolved by this
check. Docutils is a test dependency only; the SDK still has no runtime dependencies.

After installing `.[test]` and `examples/contracts`, run
`python -m pytest -q tests/test_docstrings.py`. The installed-wheel checks run
the same validation against packaged code, so this convention is checked in CI.

## Compatibility

`0.2.0` changes the public import namespace from `liuxin_alpha_plugins` to
`LiuXin_alpha_plugins`. Update static and dynamic imports and the SDK dependency
range together; there is no lowercase alias. Supported public imports and
documented contracts remain compatible throughout `0.2.x`. Later breaking public
changes require `0.3.0` and migration notes in the
[changelog](../CHANGELOG.md). Private internals are outside this guarantee.
**Exception:** `api` contains design proposals that may change within
0.2.x and have no host integration guarantee. See the [contract coverage guide](contracts.md).
The [release guide](releases.md) describes validation and publication.

SDK 0.2.0 preserves existing Provider API versions, entry-point groups, manifest
formats, contribution identities, and preference documents. The host's old
`LiuXin_alpha.plugins` and `LiuXin_alpha.providers` public paths re-export the
same SDK objects throughout 0.2.x. Exceptions, class identity, and the availability
store are shared. New code should use the SDK namespace directly.

The SDK depends on no LiuXin-alpha runtime. Shared storage, database, format,
maintenance, job, terminal and discovery contracts now belong to its `api` package;
concrete host implementations remain application-owned. Execution, persistence, management policy, installation/upgrades,
workers, concrete built-in providers including OPDS, and manual rendering stay
in the application. Gutenberg's existing command and Calibre's metadata adapter
still depend on the application. External plugin implementations remain in the
LiuXin-alpha repository; this repository owns only the shared SDK.
