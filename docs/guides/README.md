# Writing LiuXin plugins

> **PRE-ALPHA — EXPERIMENTAL SOFTWARE.** This is not suitable for production use or
> irreplaceable data, and interfaces may change before 0.3.

New here? Start with [Your first plugin](first-plugin.md). It adds a command to `liuxin`
and takes you from an empty folder to an installed package.

## Which plugin do you need?

| I want to | Write | How LiuXin finds it |
| --- | --- | --- |
| Add a command to `liuxin`, or a manual page | [CLI command](cli-commands.md) | Install the package |
| Read book records from a website, file or another program | [Provider](providers.md) | Install the package, then configure it |
| Keep files somewhere new | [Storage backend](storage.md) | Register it in code |
| Read metadata from a new file format | [Calibre-style reader](calibre-plugins.md#a-metadata-reader) | Register it in code |
| Update calculated data when the catalogue changes | [Maintenance plugin](maintenance.md) | Attach it in code |
| Add a command to the terminal browser | [Terminal command](terminal.md) | Register it in code |
| Find ebook links on a website | [Discovery source](discovery.md) | Call it from code |
| Run long work in the background | [Job handler](jobs.md) | Run your own worker |
| Convert or edit ebook files with the new contracts | [Format plugin](formats.md) | Not used by LiuXin yet |
| Use another database | [Database driver](databases.md) | Register it in code |
| Bring over a calibre plugin | [Calibre-style plugin](calibre-plugins.md) | Depends on the type |

**"Register it in code"** means that installing the package is not enough. Someone has to
write a short script that registers your plugin and then starts LiuXin. Each guide shows
how. If you have a choice, prefer a type that LiuXin finds by itself.

A package can contain several plugins, for example a Provider and a command that uses it.

## What every plugin has in common

- **Import from this SDK.** Contracts are in `LiuXin_alpha_plugins.api`. Default
  implementations are in the modules beside it, and their names end in `Base`. Subclass
  one of those and fill in what is missing.
- **Importing does nothing.** Open files and connections when LiuXin opens or calls the
  plugin, and close them afterwards.
- **LiuXin owns what it lends you.** Don't close a connection, stream or context that you
  were given, and don't keep it after your function returns.
- **Failing is fine; hiding it isn't.** Raise the error that the contract names. "I
  couldn't look" and "there is nothing there" must never look the same.
- **Keep secrets out** of settings, error messages and logs. Store the name of an
  environment variable, not a password.
- **Plugins are trusted.** Yours runs with all of LiuXin's permissions, and nothing
  isolates it.

## How stable is it?

Contracts are `stable` or `experimental`; each guide says which. Stable ones keep working
throughout 0.2.x. See [stability levels](../stability.md).

## Then what?

- [Packaging, testing and installing](packaging.md) applies to all of them.
- [Plugin authoring API](../api.md) is the reference for every contract.
- [Contract coverage](../contracts.md) lists the experimental families, including those
  that nothing can run yet.
- Python's `help()` works on every class. The docstrings say what each method must do.

This repository's tests run the code in these guides. Samples that start with
`# Inside LiuXin` need LiuXin itself, so the tests only check that they are valid Python;
they were last run against LiuXin 0.1.0 on 22 December 2026. If a sample doesn't work for
you, that's a bug.
