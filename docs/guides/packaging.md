# Packaging, testing and installing

> **PRE-ALPHA — EXPERIMENTAL SOFTWARE.** This is not suitable for production use or
> irreplaceable data, and interfaces may change before 0.3.

This applies to every kind of plugin. [Your first plugin](first-plugin.md) shows a
complete package.

## Name and dependencies

- Give the distribution its own name, such as `liuxin-provider-example`, and its own
  import name, such as `liuxin_provider_example`. Never ship files inside
  `LiuXin_alpha` or `LiuXin_alpha_plugins`.
- Depend on `liuxin-alpha-plugins>=0.2.0,<0.3`. Breaking changes to stable contracts wait
  for 0.3.0. Experimental ones can change sooner; see
  [stability levels](../stability.md).
- Depend on `liuxin-alpha` only if you import `LiuXin_alpha`. Most plugins shouldn't.
- Set `requires-python = ">=3.14"`.

## Entry points

LiuXin finds two kinds of plugin through entry points. The rest must be registered in
code; each guide shows how.

| Group | Value | Used for |
| --- | --- | --- |
| `liuxin.providers` | `package.module:object` | [Providers](providers.md) |
| `liuxin.provider_descriptors` | `package:file.json` | A Provider's settings |
| `liuxin.extensions` | `package:file.json` | [Commands](cli-commands.md) and manual pages |

JSON values name a file in your package. List it under `package-data`, or it won't be in
the wheel.

## Keep imports quiet

LiuXin lists plugins without importing them where it can, but it imports a Provider or a
command as soon as someone opens it. Importing must not open files, read settings,
contact a network or start threads. Do that work when a plugin is opened or
called, and release it when it closes.

If a library is optional, import it inside the function that uses it, so that the rest
of the plugin works without it.

## Test it

Contracts and default implementations come from this SDK, so most tests need no LiuXin.
Each guide has a test you can copy.

- **Test failures as well as success**: a missing file, a bad response, a cancelled job.
  The contracts say which exception each one should raise.
- **Test the wheel, not only the source.** Install it into a clean environment and check
  that LiuXin can see it. This catches missing data files.
- **Don't use an editable install** for a plugin with a JSON file. LiuXin ignores files
  that aren't part of the installed package.
- **Keep the network out of ordinary tests.** Give a Provider a stand-in client, as in
  the [Provider guide](providers.md#test-it).

To check types, run a type checker over your package. The SDK is typed, and a mismatch
with a contract usually shows up there first.

## Install it

**With pip**, install the wheel into the environment that runs LiuXin. This is simplest
while you develop.

**With LiuXin's installer**, plugins stay separate from the main environment, and you
can go back to an earlier set. It needs the `plugin-install` extra of `liuxin-alpha`.
Each step is a separate command:

```sh
liuxin plugins packages plan --wheel dist/liuxin_isbn_check-0.1.0-py3-none-any.whl
liuxin plugins packages apply PLAN_ID --expected-revision 0
liuxin plugins packages activate PLAN_ID --expected-revision 1
```

`plan` prints the `plan_id` and the current `revision`. `apply` installs the files
without using them, and `activate` selects them for the next time LiuXin starts. Each
step raises the revision by one. A wrong `--expected-revision` means that something else
changed in between; run `liuxin plugins packages status` to see the current one.

- **To upgrade**, raise the version, build, and repeat the three steps.
- **To undo**, run `liuxin plugins packages rollback GENERATION_ID --expected-revision N`
  with an ID from `status`.
- **To remove**, start with `plan --remove NAME`, then apply and activate.

Settings survive all of these.

## Turn it on and off

```sh
liuxin plugins list --family extension
liuxin plugins disable 'extension:liuxin-isbn-check%2Fisbn'
liuxin plugins enable 'extension:liuxin-isbn-check%2Fisbn'
```

IDs contain the distribution name and the contribution's `id`, with `/` written as
`%2F`. Commands and Providers can be turned off this way. Other families are only
listed.

## When it doesn't show up

| What you see | Likely cause |
| --- | --- |
| Nothing, and no error | Editable install, or installed into another environment |
| `Invalid package resource location or ownership` | The JSON file isn't in the wheel; add it to `package-data` |
| `Extension is disabled` | Run `liuxin plugins enable` |
| Works with pip, missing with LiuXin's installer | Applied but not activated, or LiuXin hasn't restarted |
| Your command attaches to another package's group, and is missing | That package isn't installed, or its group is disabled |

`liuxin plugins list --json` gives a `reason` for anything it found but could not use.
