"""Automatic checks for the rules in GUIDELINES.md."""

import ast
from pathlib import Path

import pytest

PROJECT_ROOT = Path(__file__).resolve().parent.parent
CHECKED_SOURCE_FILES = sorted(
    list((PROJECT_ROOT / "mic_tuner").rglob("*.py")) + list((PROJECT_ROOT / "tests").rglob("*.py"))
)
MAXIMUM_FUNCTION_LINES = 30
FORBIDDEN_NETWORK_MODULES = {
    "socket", "ssl", "urllib", "urllib2", "urllib3", "http", "httpx", "requests",
    "aiohttp", "ftplib", "smtplib", "telnetlib", "websocket", "websockets",
    "xmlrpc", "openai", "anthropic",
}


def parse_source_file(source_file):
    return ast.parse(source_file.read_text(encoding="utf-8"), filename=str(source_file))


def collect_function_definitions(source_file):
    return [
        syntax_node for syntax_node in ast.walk(parse_source_file(source_file))
        if isinstance(syntax_node, (ast.FunctionDef, ast.AsyncFunctionDef))
    ]


def collect_imported_top_level_modules(source_file):
    imported_modules = set()
    for syntax_node in ast.walk(parse_source_file(source_file)):
        if isinstance(syntax_node, ast.Import):
            imported_modules.update(alias.name.split(".")[0] for alias in syntax_node.names)
        elif isinstance(syntax_node, ast.ImportFrom) and syntax_node.module:
            imported_modules.add(syntax_node.module.split(".")[0])
    return imported_modules


def describe_source_file(source_file):
    return str(source_file.relative_to(PROJECT_ROOT))


@pytest.mark.parametrize("source_file", CHECKED_SOURCE_FILES, ids=describe_source_file)
def test_function_names_avoid_conjunction_word(source_file):
    for function_definition in collect_function_definitions(source_file):
        name_parts = function_definition.name.lower().strip("_").split("_")
        assert "and" not in name_parts, f"'{function_definition.name}' contains 'and'"


@pytest.mark.parametrize("source_file", CHECKED_SOURCE_FILES, ids=describe_source_file)
def test_functions_are_not_too_long(source_file):
    for function_definition in collect_function_definitions(source_file):
        line_count = function_definition.end_lineno - function_definition.lineno + 1
        assert line_count <= MAXIMUM_FUNCTION_LINES, (
            f"'{function_definition.name}' has {line_count} lines (max {MAXIMUM_FUNCTION_LINES})"
        )


@pytest.mark.parametrize("source_file", CHECKED_SOURCE_FILES, ids=describe_source_file)
def test_no_network_modules_are_imported(source_file):
    forbidden_imports = collect_imported_top_level_modules(source_file) & FORBIDDEN_NETWORK_MODULES
    assert not forbidden_imports, f"Network modules are not allowed: {forbidden_imports}"
