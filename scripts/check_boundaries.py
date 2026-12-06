#!/usr/bin/env python3
"""Reject application dependencies, including deferred imports and cold imports."""

import ast
import subprocess
import sys
from pathlib import Path


def check_sources(root: Path) -> list[str]:
    errors = []
    for path in sorted(root.rglob("*.py")):
        for node in ast.walk(ast.parse(path.read_text(), filename=str(path))):
            names = []
            if isinstance(node, ast.Import):
                names = [entry.name for entry in node.names]
            elif isinstance(node, ast.ImportFrom):
                names = [node.module or ""]
            elif isinstance(node, ast.Constant) and isinstance(node.value, str):
                # Literal targets passed to import_module/__import__ are caught
                # alongside static imports, even in functions not invoked here.
                names = [node.value]
            for name in names:
                if name == "LiuXin_alpha" or name.startswith("LiuXin_alpha."):
                    errors.append(
                        f"{path.name}:{node.lineno}: application reference {name}"
                    )
    return errors


def main() -> None:
    import LiuXin_alpha_plugins

    root = Path(LiuXin_alpha_plugins.__file__).parent
    errors = check_sources(root)
    modules = []
    for path in sorted(root.rglob("*.py")):
        parts = list(path.relative_to(root).with_suffix("").parts)
        if parts[-1] == "__init__":
            parts.pop()
        modules.append(".".join(["LiuXin_alpha_plugins", *parts]))
    for module in modules:
        result = subprocess.run(
            [
                sys.executable,
                "-I",
                "-B",
                "-c",
                """
import importlib, importlib.abc, sys
class RejectApplication(importlib.abc.MetaPathFinder):
    def find_spec(self, fullname, path=None, target=None):
        if fullname == 'LiuXin_alpha' or fullname.startswith('LiuXin_alpha.'):
            raise AssertionError('SDK attempted application import: ' + fullname)
sys.meta_path.insert(0, RejectApplication())
importlib.import_module(sys.argv[1])
assert not any(n == 'LiuXin_alpha' or n.startswith('LiuXin_alpha.') for n in sys.modules)
""",
                module,
            ],
            capture_output=True,
            text=True,
        )
        if result.returncode:
            errors.append(f"{module}: {result.stderr.strip()}")
    if errors:
        raise SystemExit("\n".join(errors))
    print(f"Checked {len(modules)} SDK modules: no application dependency")


if __name__ == "__main__":
    main()
