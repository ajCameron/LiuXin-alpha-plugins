#!/usr/bin/env python3
"""
Check that ``LiuXin_alpha_plugins.api`` holds contracts only, without importing it.

Rules for every module under ``src/LiuXin_alpha_plugins/api``:

1. Imports from ``LiuXin_alpha_plugins`` stay inside ``api`` (``errors`` and
   ``stability`` are allowed), including deferred and type-checking imports.
2. Interface classes (protocols and abstract base classes) have no concrete
   methods: every method body is a docstring, ``...``, ``pass`` or
   ``raise NotImplementedError``. Default implementations belong in the domain
   modules' ``...Base`` classes.
3. No class is named ``...Base``.
4. Module-level functions are private (``_name``): helpers that values use for
   their own validation. Public helpers live in the domain modules.

Value types (dataclasses, enums, exceptions and other plain classes) may keep
methods, including validation.
"""

import argparse
import ast
import sys
from pathlib import Path

PACKAGE = "LiuXin_alpha_plugins"
ALLOWED = (f"{PACKAGE}.api", f"{PACKAGE}.errors", f"{PACKAGE}.stability")
ROOT = Path(__file__).resolve().parents[1]


def _trivial(body: list[ast.stmt]) -> bool:
    """
    Say whether a function body declares rather than implements.

    :param body: Statements of a function body.
    :return: True for docstrings, ``...``, ``pass`` and ``raise NotImplementedError``.
    """
    for stmt in body:
        if isinstance(stmt, ast.Expr) and isinstance(stmt.value, ast.Constant):
            continue
        if isinstance(stmt, ast.Pass):
            continue
        if isinstance(stmt, ast.Raise) and stmt.exc is not None:
            exc = stmt.exc.func if isinstance(stmt.exc, ast.Call) else stmt.exc
            if isinstance(exc, ast.Name) and exc.id == "NotImplementedError":
                continue
        return False
    return True


def _is_interface(node: ast.ClassDef) -> bool:
    """
    Say whether a class is a protocol or an abstract base class.

    :param node: Class definition.
    :return: True when a base is ``Protocol``/``ABC`` or a method is abstract.
    """
    for base in node.bases:
        target = base.value if isinstance(base, ast.Subscript) else base
        name = (
            target.attr
            if isinstance(target, ast.Attribute)
            else getattr(target, "id", "")
        )
        if name in {"Protocol", "ABC"}:
            return True
    for keyword in node.keywords:
        if keyword.arg == "metaclass" and "ABCMeta" in ast.unparse(keyword.value):
            return True
    return any(
        isinstance(item, (ast.FunctionDef, ast.AsyncFunctionDef))
        and any("abstractmethod" in ast.unparse(d) for d in item.decorator_list)
        for item in node.body
    )


def check(source: Path) -> list[str]:
    """
    Return every rule violation under ``source/LiuXin_alpha_plugins/api``.

    :param source: The ``src`` directory holding the package.
    :return: One message per violation; empty when the tree conforms.
    """
    errors: list[str] = []
    root = source / PACKAGE / "api"
    for path in sorted(root.rglob("*.py")):
        rel = path.relative_to(source).as_posix()
        tree = ast.parse(path.read_text(encoding="utf-8"), filename=str(path))
        for node in ast.walk(tree):
            if isinstance(node, ast.ImportFrom) and node.module and not node.level:
                module = node.module
                if module.startswith(f"{PACKAGE}.") and not module.startswith(ALLOWED):
                    errors.append(f"{rel}:{node.lineno}: imports {module}")
            elif isinstance(node, ast.Import):
                for alias in node.names:
                    module = alias.name
                    if module.startswith(f"{PACKAGE}.") and not module.startswith(
                        ALLOWED
                    ):
                        errors.append(f"{rel}:{node.lineno}: imports {module}")
        for node in tree.body:
            if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
                if not node.name.startswith("_"):
                    errors.append(
                        f"{rel}:{node.lineno}: public function {node.name}; "
                        "move it to a domain module"
                    )
            elif isinstance(node, ast.ClassDef):
                if node.name.endswith("Base"):
                    errors.append(
                        f"{rel}:{node.lineno}: class {node.name}; "
                        "implementation bases belong in a domain module"
                    )
                if not _is_interface(node):
                    continue
                for item in node.body:
                    if (
                        isinstance(item, (ast.FunctionDef, ast.AsyncFunctionDef))
                        and not _trivial(item.body)
                        and not any(
                            "abstractmethod" in ast.unparse(d)
                            for d in item.decorator_list
                        )
                    ):
                        errors.append(
                            f"{rel}:{item.lineno}: {node.name}.{item.name} is concrete; "
                            "interfaces declare, Base classes implement"
                        )
    return errors


def main(argv: list[str] | None = None) -> int:
    """
    Run the check and print violations.

    :param argv: Command-line arguments; ``--source`` overrides the ``src`` path.
    :return: 0 when ``api`` is pure, otherwise 1.
    """
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[1])
    parser.add_argument("--source", type=Path, default=ROOT / "src")
    args = parser.parse_args(argv)
    errors = check(args.source)
    for error in errors:
        print(error, file=sys.stderr)
    if errors:
        return 1
    count = len(list((args.source / PACKAGE / "api").rglob("*.py")))
    print(f"API purity: {count} api modules hold contracts only")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
