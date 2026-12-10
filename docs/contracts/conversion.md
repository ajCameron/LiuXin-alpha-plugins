# Inherited conversion and profile contracts

> **PRE-ALPHA — EXPERIMENTAL SOFTWARE**
>
> These experimental contracts and examples are not suitable for production use or
> irreplaceable data. Use isolated environments and disposable copies. Experimental
> signatures may change within 0.2.x. SDK 0.2.0 is unreleased; publication remains
> deferred. Examples do not register plugins or activate missing hosts.

[Coverage/status overview](../contracts.md) · [Installation and runner](../../examples/contracts/README.md#run-every-contract-family)

Use `InputConversion[BookT, OptionsT, AcceleratorT, ImageT]` for inherited input hooks
and `OutputConversion[BookT, InputT, OptionsT, ItemT, StylizerT]` for output hooks.
The intermediate book stays generic; the example's `Book` is plain text, not OEB.
Optional GUI configuration retains parent/widget/database/option types.
Input/output declarations and ConversionOption are immutable proposals requiring
an adapter to the host's mutable recommendation machinery.

## Contracts

| Contract | Role |
| --- | --- |
| `ConversionOption` | Proposed immutable description, not the legacy mutable recommendation class. |
| `InputConversion` | Declare inherited input hooks with concrete book, options, helper and image types. |
| `OutputConversion` | Declare output hooks using explicit BookT, InputT, OptionsT, ItemT and StylizerT. |
| `ConversionConfiguration` | Declare optional GUI configuration without coupling the SDK to a widget toolkit. |
| `InputProfile` | Pre-initialization profile data, before the host expands font-size tables. |
| `OutputProfile` | Extend input profile data with output-device layout and format preferences. |
| `InputConversionDeclaration` | Proposed immutable author data; options need a legacy recommendation adapter. |
| `OutputConversionDeclaration` | Describe a proposed output format and its passive options. |

Import these names from `LiuXin_alpha_plugins.api.conversion`.
[Complete signatures and member docstrings](../../src/LiuXin_alpha_plugins/api/conversion.py)
are also available through Python `help()`; protocols have no default implementation.

## Ownership, failures and integration

The retained __call__ wrapper owns work directories, options and orchestration.
convert borrows streams; path outputs own opened handles. An input can return a
book or intermediate path; the host controls that path's lifetime. Postprocessing
and CSS specialization may mutate borrowed objects. is_periodical is a property.
The example writes UTF-8 and demonstrates a stream remaining open after output;
path-write failure can still leave partial output.

Profiles describe data before legacy initialization expands numeric fsizes into
named tuples and builds derived tables. Keep positive dpi, pixel screen dimensions
and point font sizes distinct. extra_css_modules needs the owning host's descriptor
schema. Reading a profile does not discover a device or install a converter.

## Legacy input conversion

Current host status: **compatibility**. SDK status: **experimental**.

```sh
python -m liuxin_api_example.contract_walkthrough legacy-input-conversion
```

Expected output: `legacy-input-conversion: OK`. After installing the example distribution, this
recipe can also be run directly:

```python
import logging
from io import BytesIO
from liuxin_api_example.contract_conversion import Options, TextInput

reader, options, log = TextInput(), Options(), logging.getLogger("demo")
with BytesIO(b"  Hello  ") as stream:
    book = reader.convert(stream, options, "txt", log, {})
    reader.postprocess_book(book, options, log)
    reader.specialize(book, options, log, "txt")
    assert book.text == "Hello" and book.target == "txt" and not stream.closed
```

Before host integration: Bridge legacy __call__ workspace execution and options; verify OEB/path and stream lifetimes.

## Legacy output conversion

Current host status: **compatibility**. SDK status: **experimental**.

```sh
python -m liuxin_api_example.contract_walkthrough legacy-output-conversion
```

Expected output: `legacy-output-conversion: OK`. After installing the example distribution, this
recipe can also be run directly:

```python
import logging
from io import BytesIO
from liuxin_api_example.contract_conversion import Book, Options, TextInput, TextOutput

with BytesIO() as target:
    TextOutput().convert(
        Book("Hello"),
        target,
        TextInput(),
        Options(uppercase=True),
        logging.getLogger("demo"),
    )
    assert target.getvalue() == b"HELLO" and not target.closed
```

Before host integration: Bridge the conversion pipeline and verify output errors; prefer modern api.formats for new capabilities.

## Conversion profiles

Current host status: **compatibility**. SDK status: **experimental**.

```sh
python -m liuxin_api_example.contract_walkthrough conversion-profiles
```

Expected output: `conversion-profiles: OK`. After installing the example distribution, this
recipe can also be run directly:

```python
from LiuXin_alpha_plugins.api.conversion import InputProfile, OutputProfile
from liuxin_api_example.contract_conversion import Profile

source: InputProfile = Profile()
target: OutputProfile = Profile()
assert source.screen_size[0] * 72 / source.dpi == 576.0
assert target.comic_screen_size == (760, 560)
assert source.fsizes[0] == 5.0  # Numeric data before legacy initialization.
```

Before host integration: Adapt pre-initialization profile data to the host-mutated font-size tables and CSS modules.

## Implementation and checks

Read the [example implementation](../../examples/contracts/src/liuxin_api_example/contract_conversion.py)
and [family runner](../../examples/contracts/src/liuxin_api_example/contract_walkthrough.py).
The installed-wheel suite executes every family and every Python recipe above.
Concrete implementations are structurally type-checked; protocols are not used
as a source of inherited placeholder methods. Run failures propagate with a nonzero
exit code; the runner removes its temporary directory even on failure.

## Revision 2 capability extensions

Revision 2 adds `ConversionExecutionContext` and `ConversionResolver`. The
context carries invocation services, resolved options, initialized profiles and
the existing `ConversionReport`. Resolution precedes execution: explicit values
win over recommendations, higher levels win otherwise, and conflicting equal
levels or unknown options are errors. A profile lookup can raise LookupError.

New native capabilities reuse `api.formats` and `ProviderContext`; the example
explicitly adapts a experimental context into the existing CopyText converter. OEB book
types remain host-owned generic parameters. Conversion completion does not
publish the result. Scratch files belong to the invocation, caller streams remain
borrowed, and output failures may leave partial bytes for host staging to handle.

[Capability tier overview](../plugin-tiers.md)

Exercise the revision 2 implementation through the installed runner:

```python
from liuxin_api_example.contract_walkthrough import run

run("legacy-input-conversion")
```

Revision 2 signatures: [conversion](../../src/LiuXin_alpha_plugins/api/conversion.py).
