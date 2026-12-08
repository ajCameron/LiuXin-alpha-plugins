# Optional application and GUI hooks

> **PRE-ALPHA — EXPERIMENTAL SOFTWARE**
>
> These draft contracts and examples are not suitable for production use or
> irreplaceable data. Use isolated environments and disposable copies. Draft
> signatures may change within 0.2.x. SDK 0.2.0 is unreleased; publication remains
> deferred. Examples do not register plugins or activate missing hosts.

[Coverage/status overview](../drafts.md) · [Installation and runner](../../examples/contracts/README.md#run-every-draft-family)

Specialize these protocols with the actual host/action/widget/menu/event types.
They import no Qt and create no event loop. `EbookStore` is an ebook shop UI,
unrelated to the storage `StoreAPI`. A retained marker class for editor tools has
no executable contract; only `EditorToolDeclaration` is proposed.

## Contracts

| Contract | Role |
| --- | --- |
| `InterfaceAction` | Declare an action loader using explicit HostT and ActionT types. |
| `PreferencesPage` | Declare a preferences widget factory without importing a UI toolkit. |
| `EbookStore` | An ebook shop UI extension, unrelated to storage StoreAPI. |
| `ViewerPlugin` | Declare viewer callbacks with explicit UI, menu, event and hit-test types. |
| `LibraryClosed` | Notification hook; the host must specify which database reads remain legal. |
| `EditorToolDeclaration` | New declaration proposal: the retained editor class defines no invocation API. |

Import these names from `LiuXin_alpha_plugins.api.drafts.application_ui`.
[Complete signatures and member docstrings](../../src/LiuXin_alpha_plugins/api/drafts/application_ui.py)
are also available through Python `help()`; protocols have no default implementation.

## Ownership, failures and integration

The owning GUI supplies thread affinity, object disposal, command dispatch and
preference persistence. Callback objects are borrowed; transient events/hit-test
results must not escape their callback lifetime. Viewer load_fonts returns None;
load_javascript and run_javascript use a borrowed evaluator. The example records
scripts as text and never evaluates JavaScript. Real viewers must supply trusted
code policy. The library-close host must say which database reads remain legal.
Editor declarations neither implement document access nor undo/redo.

## Interface actions

Current host status: **compatibility**. SDK status: **draft**.

```sh
python -m liuxin_api_example.draft_walkthrough interface-actions
```

Expected output: `interface-actions: OK`. After installing the example distribution, this
recipe can also be run directly:

```python
from liuxin_api_example.draft_ui import Action, Host

host = Host()
callback = Action().load_actual_plugin(host)
assert not host.messages
callback()
assert host.messages == ["Action invoked"]
```

Before promotion: Supply and test an owning GUI host and action disposal.

## Preferences pages

Current host status: **compatibility**. SDK status: **draft**.

```sh
python -m liuxin_api_example.draft_walkthrough preferences-pages
```

Expected output: `preferences-pages: OK`. After installing the example distribution, this
recipe can also be run directly:

```python
from liuxin_api_example.drafts import PreferencesExample

parent = object()
widget = PreferencesExample().create_widget(parent)
assert widget.parent is parent  # Parent and disposal belong to the GUI.
```

Before promotion: Supply and test page routing, validation and preference persistence in the owning GUI.

## Ebook store ui

Current host status: **compatibility**. SDK status: **draft**.

```sh
python -m liuxin_api_example.draft_walkthrough ebook-store-ui
```

Expected output: `ebook-store-ui: OK`. After installing the example distribution, this
recipe can also be run directly:

```python
from liuxin_api_example.draft_ui import Host, Shop

host, shop = Host(), Shop()
assert shop.load_actual_plugin(host) == "Offline sample shop"
settings = shop.config_widget()
shop.save_settings(settings)  # Validates only; no purchase or network operation.
```

Before promotion: Supply the shop host; this family is unrelated to storage StoreAPI.

## Viewer plugins

Current host status: **compatibility**. SDK status: **draft**.

```sh
python -m liuxin_api_example.draft_walkthrough viewer-plugins
```

Expected output: `viewer-plugins: OK`. After installing the example distribution, this
recipe can also be run directly:

```python
from liuxin_api_example.draft_ui import viewer_demo

viewer_demo()  # Records font, script, UI and context-menu callbacks without Qt.
```

Before promotion: Define fonts/JavaScript loading and widget/menu lifetime in the owning viewer.

## Library closed hooks

Current host status: **compatibility**. SDK status: **draft**.

```sh
python -m liuxin_api_example.draft_walkthrough library-closed-hooks
```

Expected output: `library-closed-hooks: OK`. After installing the example distribution, this
recipe can also be run directly:

```python
from liuxin_api_example.draft_walkthrough import Catalogue
from liuxin_api_example.drafts import CloseNotification

db, hook = Catalogue(), CloseNotification()
hook.run(db)
assert hook.seen == [db]
assert db.title("1") == "First"  # This fixture leaves the borrowed database open.
```

Before promotion: Specify callback ordering and which database operations remain valid on close.

## Editor tools

Current host status: **proposal**. SDK status: **draft**.

```sh
python -m liuxin_api_example.draft_walkthrough editor-tools
```

Expected output: `editor-tools: OK`. After installing the example distribution, this
recipe can also be run directly:

```python
from LiuXin_alpha_plugins.api.drafts.application_ui import EditorToolDeclaration

tool = EditorToolDeclaration("normalize-spaces", "Proposed whitespace tool")
assert tool.name == "normalize-spaces"
# There is deliberately no invented execute() method or editor host.
```

Before promotion: Implement an editor host and define document, command, undo/redo and shutdown contracts.

## Implementation and checks

Read the [example implementation](../../examples/contracts/src/liuxin_api_example/draft_ui.py)
and [family runner](../../examples/contracts/src/liuxin_api_example/draft_walkthrough.py).
The installed-wheel suite executes every family and every Python recipe above.
Concrete implementations are structurally type-checked; protocols are not used
as a source of inherited placeholder methods. Run failures propagate with a nonzero
exit code; the runner removes its temporary directory even on failure.
