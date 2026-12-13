"""Resolve options and profiles, then invoke an existing native format converter."""

from collections.abc import Mapping, Sequence
from dataclasses import dataclass
from pathlib import Path

from LiuXin_alpha_plugins.api.conversion import (
    ConversionExecutionContext,
    ConversionOption,
    ConversionResolver,
)
from LiuXin_alpha_plugins.api.execution import InvocationContext
from LiuXin_alpha_plugins.api.formats import ConversionReport, ProviderContext
from liuxin_api_example import CopyText
from liuxin_api_example.tier_execution import Context


class Resolver:
    """Resolve a deliberately small native conversion configuration."""

    def resolve_options(
        self, declarations: Sequence[ConversionOption], supplied: Mapping[str, object]
    ) -> Mapping[str, object]:
        """Apply explicit values before ranked recommendations and reject ambiguity."""
        known = {entry.name for entry in declarations}
        if set(supplied) - known:
            raise ValueError("unknown option")
        resolved: dict[str, object] = dict(supplied)
        for name in known - supplied.keys():
            candidates = [entry for entry in declarations if entry.name == name]
            level = max(entry.level for entry in candidates)
            best = [
                entry.recommended_value for entry in candidates if entry.level == level
            ]
            if any(value != best[0] for value in best):
                raise ValueError("conflicting recommendations")
            resolved[name] = best[0]
        if "mode" in resolved and resolved["mode"] != "copy":
            raise ValueError("unsupported mode")
        return resolved

    def input_profile(self, name: str) -> str:
        """Resolve the only supported fixture input profile."""
        if name != "text":
            raise LookupError(name)
        return name

    def output_profile(self, name: str) -> str:
        """Resolve the only supported fixture output profile."""
        return self.input_profile(name)


@dataclass
class ConversionServices:
    """Compose a resolved conversion context; no pipeline is installed."""

    invocation: InvocationContext
    options: Mapping[str, object]
    input_profile: str
    output_profile: str
    report: ConversionReport


def conversion_demo(root: Path) -> None:
    """Use the supported native converter with a draft context adapter."""
    resolver: ConversionResolver[Mapping[str, object], str, str] = Resolver()
    options = resolver.resolve_options(
        (ConversionOption("mode", "Copy text", "copy"),), {}
    )
    context: ConversionExecutionContext[Mapping[str, object], str, str] = (
        ConversionServices(
            Context(root),
            options,
            resolver.input_profile("text"),
            resolver.output_profile("text"),
            ConversionReport(),
        )
    )
    source, target = root / "source.txt", root / "output.txt"
    source.write_text("Unicode: café", encoding="utf-8")
    context.invocation.check_cancelled()
    native = ProviderContext(
        options=dict(context.options),
        log=context.invocation.logger,
        work_dir=root,
        report=context.report,
    )
    CopyText().convert(source, "txt", target, "txt", context=native)
    assert target.read_bytes() == source.read_bytes()
