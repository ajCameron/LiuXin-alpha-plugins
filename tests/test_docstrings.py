"""Validate shipped docstrings as reStructuredText without importing host code."""

import ast
import io
import json
import re
from importlib.resources import files
from pathlib import Path

import pytest
from docutils import nodes
from docutils.core import publish_doctree
from docutils.parsers.rst import roles

ROOT = Path(__file__).resolve().parents[1]
SDK = Path(str(files("LiuXin_alpha_plugins")))
EXAMPLES = Path(str(files("liuxin_api_example")))
DEFINITIONS = (ast.Module, ast.ClassDef, ast.FunctionDef, ast.AsyncFunctionDef)
NON_RST_SECTIONS = re.compile(
    r"(?m)^\s*(?:Args|Arguments|Parameters|Returns|Raises|Attributes|Yields):\s*$"
    r"|^\s*(?:Parameters|Returns|Raises|Attributes|Yields)\n\s*-+\s*$"
)

# Phrases from generated docstrings that satisfied the other checks but said nothing.
FILLER = re.compile(
    r"Perform the .{0,60}? operation"
    r"|operation under explicit"
    r"|Value supplied for .{0,60}? under"
    r"|Abstract (?:contract\b|backend hook|declarations? describe)"
    r"|isabstract\("
    r"|The normalized value, metadata record"
    r"|result of the documented operation"
    r"|the operation mutates state, writes output"
    r"|Exercise .{0,120}? through a"
    r"|python -m pytest"
)


def filler(doc):
    """Return the generated phrases in a docstring, ignoring how lines are wrapped."""
    return FILLER.findall(re.sub(r"\s+", " ", doc))


@pytest.fixture(autouse=True)
def sphinx_roles(monkeypatch):
    """Recognize the SDK's Sphinx Python roles during syntax-only validation."""

    def reference(name, rawtext, text, lineno, inliner, options=None, content=None):
        return [nodes.literal(rawtext, text, **(options or {}))], []

    # Docutils supplies the RST parser; these roles normally come from Sphinx.
    # This checks their syntax, not whether the reference target can be resolved.
    for name in ("class", "func", "meth"):
        monkeypatch.setitem(roles._roles, name, reference)


def rst_errors(doc):
    """Return parser diagnostics and incompatible section/field formatting."""
    errors = []
    if NON_RST_SECTIONS.search(doc):
        errors.append("Use reStructuredText fields instead of Google/NumPy sections.")
    if "```" in doc:
        errors.append(
            "Use a reStructuredText literal block instead of Markdown fences."
        )
    warnings = io.StringIO()
    tree = publish_doctree(
        doc,
        settings_overrides={
            "halt_level": 5,
            "report_level": 2,
            "warning_stream": warnings,
            "raw_enabled": False,
            "file_insertion_enabled": False,
            "syntax_highlight": "none",
        },
    )
    if warnings.getvalue():
        errors.append(warnings.getvalue())
    for field in tree.findall(nodes.field):
        if not field[1].astext().strip():
            errors.append(f"Empty field: {field[0].astext()}")
    return errors


@pytest.mark.parametrize(
    "directory",
    [SDK, EXAMPLES, ROOT / "scripts", ROOT / "tests"],
    ids=["sdk", "examples", "scripts", "tests"],
)
def test_existing_docstrings_use_restructuredtext(directory):
    errors = []
    count = 0
    for source in sorted(directory.rglob("*.py")):
        text = source.read_text(encoding="utf-8")
        lines = text.splitlines()
        for node in ast.walk(ast.parse(text)):
            if isinstance(node, DEFINITIONS) and (doc := ast.get_docstring(node)):
                count += 1
                expression = node.body[0]
                location = f"{source.relative_to(directory)}:{expression.lineno}"
                errors.extend(f"{location}: {error}" for error in rst_errors(doc))
                if "\n" in doc:
                    opening = lines[expression.lineno - 1].strip()
                    closing = lines[expression.end_lineno - 1].strip()
                    if opening not in ('"""', 'r"""') or closing != '"""':
                        errors.append(
                            f"{location}: Put multiline quotes on their own lines."
                        )
    assert count, f"No docstrings found under {directory}"
    assert errors == []


@pytest.mark.parametrize("directory", [SDK, EXAMPLES], ids=["sdk", "examples"])
def test_docstrings_describe_their_own_definition(directory):
    """Reject generated text; say what the definition does, or show a real example."""
    errors = []
    for source in sorted(directory.rglob("*.py")):
        for node in ast.walk(ast.parse(source.read_text(encoding="utf-8"))):
            if isinstance(node, DEFINITIONS) and (doc := ast.get_docstring(node)):
                location = f"{source.relative_to(directory)}:{node.body[0].lineno}"
                errors.extend(f"{location}: {phrase!r}" for phrase in filler(doc))
    assert errors == []


@pytest.mark.parametrize(
    "doc",
    [
        "Perform the extend operation under explicit file-format and conversion rules.",
        ":param edge: Value supplied for edge under the utility contract.",
        "Return the row.\n\nAbstract contract; the backend supplies this operation.",
        ":return: The normalized value, metadata record, path, stream result or\n"
        "    collection described above.",
        ":return: None; the operation mutates state, writes output or performs cleanup.",
        "Example:\n    Exercise Plugin.run through a regression in the host::\n\n"
        "        python -m pytest -q tests/plugins",
    ],
)
def test_filler_check_rejects_generated_text(doc):
    assert filler(doc)


def test_filler_check_accepts_specific_text():
    doc = (
        "Add every edge from an iterable to the registry.\n\n"
        ":param edges: Edges to register, in any order.\n:return: None."
    )
    assert filler(doc) == []


def test_contract_fields_match_signatures_and_declaration_attributes():
    inventory = json.loads((SDK / "api/coverage.json").read_text())
    modules = {
        target.rsplit(".", 1)[0]
        for row in inventory["families"]
        for target in row["contracts"]
    }
    for module in sorted(modules):
        source = SDK.parent.joinpath(*module.split(".")).with_suffix(".py")
        for node in ast.walk(ast.parse(source.read_text(encoding="utf-8"))):
            if not isinstance(
                node, (ast.ClassDef, ast.FunctionDef, ast.AsyncFunctionDef)
            ):
                continue
            doc = ast.get_docstring(node)
            assert doc, (source.name, node.name)
            if isinstance(node, ast.ClassDef):
                if any(
                    isinstance(d, ast.Call)
                    and isinstance(d.func, ast.Name)
                    and d.func.id == "dataclass"
                    for d in node.decorator_list
                ):
                    attributes = [
                        a.target.id for a in node.body if isinstance(a, ast.AnnAssign)
                    ]
                    assert re.findall(r"(?m)^:ivar (\w+):", doc) == attributes
                continue
            parameters = [
                a.arg
                for a in node.args.posonlyargs + node.args.args
                if a.arg not in ("self", "cls")
            ]
            if node.args.vararg:
                parameters.append(node.args.vararg.arg)
            parameters.extend(a.arg for a in node.args.kwonlyargs)
            if node.args.kwarg:
                parameters.append(node.args.kwarg.arg)
            fields = re.findall(r"(?m)^:([^:\n]+):", doc)
            required = [*(f"param {name}" for name in parameters), "return"]
            assert fields[: len(required)] == required, (
                source.name,
                node.name,
                fields,
            )
            assert all(
                name.startswith("raises ") for name in fields[len(required) :]
            ), (
                source.name,
                node.name,
                fields,
            )
            # Field lists follow a blank line (one or more).
            assert "\n\n:" in doc, (source.name, node.name)


@pytest.mark.parametrize(
    "doc",
    [
        "Summary.\n\nArgs:\n    value: Input.",
        "Summary.\n\nReturns\n-------\nResult.",
        "Summary.\n\n```python\nvalue = 1\n```",
        "Summary.\n\n:param value:",
        "Summary with a broken ``literal.",
        "Example:\n    class Example:\n        value = 1\n"
        "        def run(self):\n            return self.value",
    ],
)
def test_checker_rejects_incompatible_or_broken_documentation(doc):
    assert rst_errors(doc)


def test_checker_accepts_fields_doctests_literals_and_sphinx_references():
    doc = (
        "Return a :class:`str` from :func:`convert`.\n\n"
        "Example:\n    >>> convert(1)\n    '1'\n\n"
        "Equivalent code::\n\n    result = convert(1)\n\n\n"
        ":param value: Input to convert.\n:return: Converted text.\n"
        ":raises ValueError: If conversion fails."
    )
    assert rst_errors(doc) == []
