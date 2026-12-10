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
            expected = methods(host / binding["source"], binding["class"])
            actual = methods(api.joinpath(*module.split(".")).with_suffix(".py"), cls)
        except (OSError, StopIteration, SyntaxError) as exc:
            errors.append(f"{target}: cannot read class: {exc}")
            continue
        source_tree = ast.parse((host / binding["source"]).read_text())
        source_cls = next(
            n
            for n in source_tree.body
            if isinstance(n, ast.ClassDef) and n.name == binding["class"]
        )
        attributes = {
            target.id
            for n in source_cls.body
            if isinstance(n, ast.Assign)
            for target in n.targets
            if isinstance(target, ast.Name)
        }
        attributes.update(
            n.target.id
            for n in source_cls.body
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
            elif shape(actual[name]) != shape(expected[name]):
                errors.append(f"{target}.{name}: call shape differs from host")
        for name in omissions.keys() - expected.keys():
            errors.append(f"{target}.{name}: stale omission")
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
