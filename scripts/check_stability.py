#!/usr/bin/env python3
"""
Check SDK stability markers without importing the SDK.

Rules:

1. Every module under ``src/LiuXin_alpha_plugins`` assigns ``__stability__`` a
   string literal: ``stable``, ``experimental`` or ``retired``.
2. Modules named by ``api/coverage.json`` contracts are not ``stable``. A module
   whose families are all ``retired`` on the host is ``retired``.
3. A stable module imports names from a non-stable SDK module only if each name is
   listed in its ``__experimental__`` tuple, and it never imports a non-stable
   module object. Every ``__experimental__`` entry must be such an import.
"""

import argparse
import ast
import json
import sys
from collections.abc import Iterator
from pathlib import Path

PACKAGE = "LiuXin_alpha_plugins"
LEVELS = {"stable", "experimental", "retired"}
ROOT = Path(__file__).resolve().parents[1]


def modules(source: Path) -> Iterator[tuple[str, Path]]:
    """
    Yield each SDK module name and its file.

    :param source: The ``src`` directory holding the package.
    :return: Module names paired with paths, in path order.
    """
    for path in sorted((source / PACKAGE).rglob("*.py")):
        parts = list(path.relative_to(source).with_suffix("").parts)
        if parts[-1] == "__init__":
            parts.pop()
        yield ".".join(parts), path


def literal_assignment(tree: ast.Module, name: str) -> object:
    """
    Return the literal value of a top-level assignment, or None if absent.

    :param tree: Parsed module.
    :param name: Assigned name to find.
    :return: The evaluated literal; ``...`` when the value is not a literal.
    """
    for node in tree.body:
        targets = (
            node.targets
            if isinstance(node, ast.Assign)
            else [node.target]
            if isinstance(node, ast.AnnAssign) and node.value is not None
            else []
        )
        if any(isinstance(t, ast.Name) and t.id == name for t in targets):
            try:
                return ast.literal_eval(node.value)  # type: ignore[arg-type]
            except ValueError:
                return ...
    return None


def check(source: Path) -> list[str]:
    """
    Return every rule violation in the SDK below ``source``.

    :param source: The ``src`` directory holding the package.
    :return: One message per violation; empty when the tree conforms.
    """
    errors: list[str] = []
    trees: dict[str, ast.Module] = {}
    levels: dict[str, str] = {}
    for name, path in modules(source):
        tree = ast.parse(path.read_text(encoding="utf-8"), filename=str(path))
        trees[name] = tree
        level = literal_assignment(tree, "__stability__")
        if level is None:
            errors.append(f"{name}: missing __stability__")
        elif level not in LEVELS:
            errors.append(f"{name}: __stability__ must be one of {sorted(LEVELS)}")
        else:
            levels[name] = str(level)

    inventory = json.loads(
        (source / PACKAGE / "api" / "coverage.json").read_text(encoding="utf-8")
    )
    families: dict[str, set[str]] = {}
    for family in inventory["families"]:
        for contract in family["contracts"]:
            module = contract.rsplit(".", 1)[0]
            families.setdefault(module, set()).add(family["host_status"])
    for module, statuses in sorted(families.items()):
        level = levels.get(module)
        if level is None:
            if module not in trees:
                errors.append(f"coverage.json names missing module {module}")
            continue
        expected = "retired" if statuses == {"retired"} else "experimental"
        if level != expected:
            errors.append(
                f"{module}: coverage.json families {sorted(statuses)} require"
                f" __stability__ = {expected!r}, not {level!r}"
            )

    for name, tree in trees.items():
        if levels.get(name) != "stable":
            continue
        declared = literal_assignment(tree, "__experimental__")
        if declared is ...:
            errors.append(f"{name}: __experimental__ must be a literal tuple")
            declared = ()
        allowed = set(declared or ())
        used: set[str] = set()
        package = name if (source / Path(*name.split("."))).is_dir() else None
        for node in ast.walk(tree):
            if isinstance(node, ast.Import):
                for alias in node.names:
                    if levels.get(alias.name, "stable") != "stable":
                        errors.append(
                            f"{name}: stable module imports {alias.name}"
                            f" ({levels[alias.name]})"
                        )
            elif isinstance(node, ast.ImportFrom):
                origin = node.module or ""
                if node.level:
                    base = (package or name.rsplit(".", 1)[0]).split(".")
                    base = base[: len(base) - node.level + 1]
                    origin = ".".join([*base, *([node.module] if node.module else [])])
                for alias in node.names:
                    submodule = f"{origin}.{alias.name}"
                    if submodule in levels and levels[submodule] != "stable":
                        errors.append(
                            f"{name}: stable module imports {submodule}"
                            f" ({levels[submodule]})"
                        )
                    elif levels.get(origin, "stable") != "stable":
                        exported = alias.asname or alias.name
                        if exported in allowed:
                            used.add(exported)
                        else:
                            errors.append(
                                f"{name}: stable module imports {exported} from"
                                f" {origin} ({levels[origin]}); list it in"
                                " __experimental__"
                            )
        for stale in sorted(allowed - used):
            errors.append(
                f"{name}: __experimental__ lists {stale}, which is not imported"
                " from a non-stable module"
            )
    return errors


def main(argv: list[str] | None = None) -> int:
    """
    Run the check and print violations.

    :param argv: Command-line arguments; ``--source`` overrides the ``src`` path.
    :return: 0 when the tree conforms, otherwise 1.
    """
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[1])
    parser.add_argument("--source", type=Path, default=ROOT / "src")
    args = parser.parse_args(argv)
    errors = check(args.source)
    for error in errors:
        print(error, file=sys.stderr)
    if errors:
        return 1
    counts = {level: 0 for level in sorted(LEVELS)}
    for _name, path in modules(args.source):
        level = literal_assignment(
            ast.parse(path.read_text(encoding="utf-8")), "__stability__"
        )
        counts[str(level)] += 1
    print(
        "Stability markers: "
        + ", ".join(f"{count} {level}" for level, count in counts.items())
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
