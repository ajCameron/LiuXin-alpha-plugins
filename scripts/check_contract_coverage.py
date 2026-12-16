"""
Read-only AST audit of contract method shapes against a supplied host checkout.

This checks names, argument order/kinds/requiredness and decorators, not semantic
or binary compatibility. Omitted public methods must be explicitly accounted for
in coverage.json. Annotations and default values may differ as documented in
../docs/contracts.md. No host module is imported or executed.
"""

import argparse
import ast
import json
from pathlib import Path

SPECIAL_METHODS = {"__enter__", "__exit__", "__getitem__", "__call__"}


def methods(path: Path, name: str) -> dict[str, ast.FunctionDef]:
    tree = ast.parse(path.read_text(encoding="utf-8"), filename=str(path))
    cls = next(n for n in tree.body if isinstance(n, ast.ClassDef) and n.name == name)
    return class_methods(cls)


def class_methods(cls: ast.ClassDef) -> dict[str, ast.FunctionDef]:
    """Read directly declared public hooks, including property setters."""
    result = {}
    for node in cls.body:
        if isinstance(node, ast.FunctionDef) and (
            not node.name.startswith("_") or node.name in SPECIAL_METHODS
        ):
            suffix = (
                ".setter"
                if any(ast.unparse(d).endswith(".setter") for d in node.decorator_list)
                else ""
            )
            result[node.name + suffix] = node
    return result


class Sources:
    """Resolve explicit compatibility imports and bases without executing code."""

    def __init__(self, host: Path, api: Path):
        self.roots = {
            "LiuXin_alpha": host / "src/LiuXin_alpha",
            "LiuXin_alpha_plugins": api.parent,
        }

    def resolve(self, identity: str, seen: frozenset[str] = frozenset()):
        """Return a defining class and its module, rejecting unresolved cycles."""
        if identity in seen:
            raise ValueError(f"cyclic class alias: {identity}")
        seen = seen | {identity}
        module, name = identity.rsplit(".", 1)
        package, *parts = module.split(".")
        if package not in self.roots:
            raise ValueError(f"class outside audited packages: {identity}")
        path = self.roots[package].joinpath(*parts).with_suffix(".py")
        if not path.is_file():
            path = self.roots[package].joinpath(*parts) / "__init__.py"
        tree = ast.parse(path.read_text(encoding="utf-8"), filename=str(path))
        aliases = {}
        for node in self.declarations(tree.body):
            if isinstance(node, ast.ClassDef) and node.name == name:
                return identity, node, aliases
            if isinstance(node, ast.ImportFrom):
                origin = node.module or ""
                if node.level:
                    parent = (
                        module
                        if path.name == "__init__.py"
                        else module.rpartition(".")[0]
                    )
                    from importlib.util import resolve_name

                    origin = resolve_name("." * node.level + origin, parent)
                aliases.update(
                    {a.asname or a.name: origin + "." + a.name for a in node.names}
                )
            elif isinstance(node, ast.Import):
                aliases.update({a.asname or a.name: a.name for a in node.names})
            elif isinstance(node, ast.Assign) and isinstance(
                node.value, (ast.Name, ast.Attribute)
            ):
                target = self.qualify(module, ast.unparse(node.value), aliases)
                aliases.update(
                    {a.id: target for a in node.targets if isinstance(a, ast.Name)}
                )
        if name in aliases:
            return self.resolve(aliases[name], seen)
        raise ValueError(f"missing class or explicit alias: {identity}")

    @staticmethod
    def declarations(nodes):
        """Read runtime aliases, including type-specialized compatibility exports."""
        for node in nodes:
            if (
                isinstance(node, ast.If)
                and isinstance(node.test, ast.Name)
                and node.test.id == "TYPE_CHECKING"
            ):
                yield from Sources.declarations(node.orelse)
            else:
                yield node

    @staticmethod
    def qualify(module, name, aliases):
        """Expand a local import prefix or retain a same-module reference."""
        prefix, dot, rest = name.partition(".")
        return aliases.get(prefix, module + "." + prefix) + (dot + rest if dot else "")

    def lineage(self, identity, target, seen=frozenset()):
        """Return only the compatibility path to a declared SDK implementation."""
        canonical, cls, aliases = self.resolve(identity)
        if canonical == target:
            return [cls]
        if canonical in seen:
            return []
        for base in cls.bases:
            if isinstance(base, ast.Subscript):
                base = base.value
            name = self.qualify(
                canonical.rpartition(".")[0], ast.unparse(base), aliases
            )
            if not name.startswith(("LiuXin_alpha.", "LiuXin_alpha_plugins.")):
                continue
            try:
                path = self.lineage(name, target, seen | {canonical})
            except ValueError, OSError:
                continue
            if path:
                return [*path, cls]
        return []


def source_classes(host: Path, api: Path, binding: dict) -> list[ast.ClassDef]:
    """Check a migrated binding's ancestry before auditing inherited declarations."""
    if implementation := binding.get("implementation"):
        parts = list(Path(binding["source"]).with_suffix("").parts[1:])
        if parts[-1] == "__init__":
            parts.pop()
        identity = ".".join([*parts, binding["class"]])
        classes = Sources(host, api).lineage(identity, implementation)
        if not classes:
            raise ValueError(f"{identity} no longer derives from {implementation}")
        return classes
    tree = ast.parse((host / binding["source"]).read_text(encoding="utf-8"))
    return [
        next(
            n
            for n in tree.body
            if isinstance(n, ast.ClassDef) and n.name == binding["class"]
        )
    ]


def shape(node: ast.FunctionDef) -> tuple:
    args = node.args
    positional = args.posonlyargs + args.args
    required = len(positional) - len(args.defaults)
    params = [
        (
            arg.arg,
            "positional-only" if i < len(args.posonlyargs) else "positional",
            i < required,
        )
        for i, arg in enumerate(positional)
    ]
    if args.vararg:
        params.append((args.vararg.arg, "vararg", False))
    params.extend(
        (arg.arg, "keyword-only", default is None)
        for arg, default in zip(args.kwonlyargs, args.kw_defaults)
    )
    if args.kwarg:
        params.append((args.kwarg.arg, "kwarg", False))
    decorators = tuple(
        ast.unparse(d)
        for d in node.decorator_list
        if ast.unparse(d) in {"classmethod", "staticmethod", "property"}
        or ast.unparse(d).endswith(".setter")
    )
    return tuple(params), decorators


def audit(host: Path, api: Path) -> list[str]:
    data = json.loads((api / "coverage.json").read_text())
    errors = []
    for entry in data["families"]:
        if entry.get("origin") == "new-design":
            if entry["source"] is not None or entry["host_status"] != "not-integrated":
                errors.append(f"{entry['id']}: new design claims a host binding")
            continue
        if not (host / entry["source"]).is_file():
            errors.append(f"{entry['id']}: missing host evidence {entry['source']}")
    for binding in data["bindings"]:
        target = binding["contract"]
        module, cls = target.rsplit(".", 1)
        try:
            classes = source_classes(host, api, binding)
            expected = {
                name: node
                for source_cls in classes
                for name, node in class_methods(source_cls).items()
            }
            actual = methods(api.joinpath(*module.split(".")).with_suffix(".py"), cls)
        except (OSError, StopIteration, SyntaxError, ValueError) as exc:
            errors.append(f"{target}: cannot read class: {exc}")
            continue
        declarations = [node for source_cls in classes for node in source_cls.body]
        attributes = {
            target.id
            for n in declarations
            if isinstance(n, ast.Assign)
            for target in n.targets
            if isinstance(target, ast.Name)
        }
        attributes.update(
            n.target.id
            for n in declarations
            if isinstance(n, ast.AnnAssign) and isinstance(n.target, ast.Name)
        )
        for name in binding.get("attributes", []):
            node = actual.pop(name, None)
            if (
                name not in attributes
                or node is None
                or shape(node) != ((("self", "positional", True),), ("property",))
            ):
                errors.append(f"{target}.{name}: expected read-only attribute port")
        omissions = binding["omitted_methods"]
        for name in expected.keys() | actual.keys():
            if name in omissions:
                if name not in expected or name in actual or not omissions[name]:
                    errors.append(f"{target}.{name}: stale or unexplained omission")
            elif name not in actual or name not in expected:
                errors.append(f"{target}.{name}: unaccounted method")
            elif name in binding.get("compatible_extensions", {}):
                extension = binding["compatible_extensions"][name]
                recorded = (
                    tuple(tuple(p) for p in extension["parameters"]),
                    tuple(extension["decorators"]),
                )
                contract_shape = extension["contract_shape"]
                original = (
                    tuple(tuple(p) for p in contract_shape[0]),
                    tuple(contract_shape[1]),
                )
                if (
                    not extension.get("reason")
                    or shape(expected[name]) != recorded
                    or original != shape(actual[name])
                    or recorded == original
                ):
                    errors.append(
                        f"{target}.{name}: stale or changed compatible extension"
                    )
            elif shape(actual[name]) != shape(expected[name]):
                errors.append(f"{target}.{name}: call shape differs from host")
        for name in omissions.keys() - expected.keys():
            errors.append(f"{target}.{name}: stale omission")
        for name in binding.get("compatible_extensions", {}).keys() - (
            expected.keys() & actual.keys()
        ):
            errors.append(f"{target}.{name}: stale compatible extension")
    legacy = json.loads(
        (host / "src/LiuXin_alpha/plugins/management/legacy_families.json").read_text()
    )
    statuses = {f["id"]: f["host_status"] for f in data["families"]}
    # application-families is an umbrella row, broken out into individual hooks.
    for row in legacy:
        if row["name"] == "application-families":
            if row["status"] != "compatibility":
                errors.append("application-families: umbrella status changed")
        elif statuses.get(row["name"]) != row["status"]:
            errors.append(f"{row['name']}: host management status not covered")
    return errors


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--host", type=Path, required=True)
    parser.add_argument(
        "--api",
        type=Path,
        default=Path(__file__).resolve().parents[1] / "src/LiuXin_alpha_plugins/api",
    )
    args = parser.parse_args()
    errors = audit(args.host, args.api)
    if errors:
        raise SystemExit("\n".join(errors))
    data = json.loads((args.api / "coverage.json").read_text())
    print(
        f"Contract coverage: {len(data['families'])} families and "
        f"{len(data['bindings'])} source bindings checked; no host imports"
    )


if __name__ == "__main__":
    main()
