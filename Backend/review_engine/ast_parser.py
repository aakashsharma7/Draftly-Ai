"""AST-based code parser using tree-sitter for Python and JavaScript."""

from __future__ import annotations

import importlib
import os
import tempfile
from dataclasses import dataclass, field
from pathlib import Path
from typing import Literal

import tree_sitter_python as tspython
import tree_sitter_javascript as tsjavascript
from tree_sitter import Language, Node, Parser


# ── Language Setup ────────────────────────────────────────────────────────────
PY_LANGUAGE = Language(tspython.language())
JS_LANGUAGE = Language(tsjavascript.language())

LANGUAGE_MAP: dict[str, Language] = {
    ".py": PY_LANGUAGE,
    ".js": JS_LANGUAGE,
    ".jsx": JS_LANGUAGE,
    ".ts": JS_LANGUAGE,
    ".tsx": JS_LANGUAGE,
}


@dataclass
class FunctionInfo:
    name: str
    start_line: int
    end_line: int
    parameters: list[str]
    body_preview: str  # first 5 lines
    has_docstring: bool


@dataclass
class ClassInfo:
    name: str
    start_line: int
    end_line: int
    methods: list[str]


@dataclass
class ImportInfo:
    module: str
    names: list[str]
    line: int


@dataclass
class ASTParseResult:
    language: str
    functions: list[FunctionInfo] = field(default_factory=list)
    classes: list[ClassInfo] = field(default_factory=list)
    imports: list[ImportInfo] = field(default_factory=list)
    parse_error: bool = False

    def to_context_block(self) -> str:
        """Format AST result as a structured string for LLM context."""
        lines = [f"Language: {self.language}"]

        if self.imports:
            imports_str = ", ".join(i.module for i in self.imports[:10])
            lines.append(f"Imports: {imports_str}")

        if self.classes:
            for cls in self.classes:
                methods_str = ", ".join(cls.methods[:8])
                lines.append(f"Class '{cls.name}' (L{cls.start_line}): methods=[{methods_str}]")

        if self.functions:
            for fn in self.functions:
                params_str = ", ".join(fn.parameters)
                lines.append(
                    f"Function '{fn.name}'({params_str}) L{fn.start_line}-{fn.end_line}"
                    + (" [has_docstring]" if fn.has_docstring else "")
                )

        return "\n".join(lines)


def _get_node_text(node: Node, source: bytes) -> str:
    return source[node.start_byte:node.end_byte].decode("utf-8", errors="replace")


def _extract_python(tree_root: Node, source: bytes) -> tuple[list[FunctionInfo], list[ClassInfo], list[ImportInfo]]:
    functions, classes, imports = [], [], []
    source_lines = source.decode("utf-8", errors="replace").splitlines()

    def walk(node: Node, depth: int = 0):
        if node.type == "function_definition":
            name_node = node.child_by_field_name("name")
            params_node = node.child_by_field_name("parameters")
            body_node = node.child_by_field_name("body")

            fn_name = _get_node_text(name_node, source) if name_node else "unknown"
            params = []
            if params_node:
                for child in params_node.children:
                    if child.type in ("identifier", "typed_parameter"):
                        params.append(_get_node_text(child, source))

            body_lines = source_lines[node.start_point[0]:node.end_point[0] + 1]
            preview = "\n".join(body_lines[:5])
            has_docstring = body_node is not None and any(
                c.type == "expression_statement" and
                any(gc.type == "string" for gc in c.children)
                for c in body_node.children[:2]
            )

            functions.append(FunctionInfo(
                name=fn_name,
                start_line=node.start_point[0] + 1,
                end_line=node.end_point[0] + 1,
                parameters=params,
                body_preview=preview,
                has_docstring=has_docstring,
            ))

        elif node.type == "class_definition":
            name_node = node.child_by_field_name("name")
            cls_name = _get_node_text(name_node, source) if name_node else "unknown"
            methods = []
            body_node = node.child_by_field_name("body")
            if body_node:
                for child in body_node.children:
                    if child.type == "function_definition":
                        mn = child.child_by_field_name("name")
                        if mn:
                            methods.append(_get_node_text(mn, source))
            classes.append(ClassInfo(
                name=cls_name,
                start_line=node.start_point[0] + 1,
                end_line=node.end_point[0] + 1,
                methods=methods,
            ))

        elif node.type in ("import_statement", "import_from_statement"):
            module = ""
            names = []
            if node.type == "import_from_statement":
                mod_node = node.child_by_field_name("module_name")
                if mod_node:
                    module = _get_node_text(mod_node, source)
                for child in node.children:
                    if child.type == "dotted_name" and child != mod_node:
                        names.append(_get_node_text(child, source))
                    elif child.type == "aliased_import":
                        n = child.child_by_field_name("name")
                        if n:
                            names.append(_get_node_text(n, source))
            else:
                for child in node.children:
                    if child.type in ("dotted_name", "aliased_import"):
                        names.append(_get_node_text(child, source))
                module = names[0] if names else ""
                names = names[1:]
            imports.append(ImportInfo(module=module, names=names, line=node.start_point[0] + 1))

        for child in node.children:
            walk(child, depth + 1)

    walk(tree_root)
    return functions, classes, imports


def _extract_javascript(tree_root: Node, source: bytes) -> tuple[list[FunctionInfo], list[ClassInfo], list[ImportInfo]]:
    """Extract functions, classes, and imports from JavaScript/TypeScript AST."""
    functions, classes, imports = [], [], []
    source_lines = source.decode("utf-8", errors="replace").splitlines()

    def walk(node: Node, depth: int = 0):
        # Function declarations and arrow functions
        if node.type in ("function_declaration", "generator_function_declaration"):
            name_node = node.child_by_field_name("name")
            params_node = node.child_by_field_name("parameters")

            fn_name = _get_node_text(name_node, source) if name_node else "anonymous"
            params = []
            if params_node:
                for child in params_node.children:
                    if child.type in ("identifier", "type_annotation"):
                        params.append(_get_node_text(child, source))

            body_node = node.child_by_field_name("body")
            body_lines = source_lines[node.start_point[0]:node.end_point[0] + 1] if body_node else []
            preview = "\n".join(body_lines[:5]) if body_lines else ""

            functions.append(FunctionInfo(
                name=fn_name,
                start_line=node.start_point[0] + 1,
                end_line=node.end_point[0] + 1,
                parameters=params,
                body_preview=preview,
                has_docstring=False,  # JS docstrings use JSDoc comments
            ))

        # Arrow functions assigned to identifiers
        elif node.type == "lexical_declaration":
            for child in node.children:
                if child.type == "variable_declarator":
                    val = child.child_by_field_name("value")
                    if val and val.type == "arrow_function":
                        name_node = child.child_by_field_name("name")
                        params_node = val.child_by_field_name("parameters")
                        fn_name = _get_node_text(name_node, source) if name_node else "anonymous"
                        params = []
                        if params_node:
                            for p in params_node.children:
                                if p.type == "identifier":
                                    params.append(_get_node_text(p, source))
                        functions.append(FunctionInfo(
                            name=fn_name,
                            start_line=node.start_point[0] + 1,
                            end_line=node.end_point[0] + 1,
                            parameters=params,
                            body_preview="",
                            has_docstring=False,
                        ))

        # Class definitions
        elif node.type == "class_declaration":
            name_node = node.child_by_field_name("name")
            cls_name = _get_node_text(name_node, source) if name_node else "anonymous"
            methods = []
            body_node = node.child_by_field_name("body")
            if body_node:
                for child in body_node.children:
                    if child.type in ("method_definition", "generator_method"):
                        mn = child.child_by_field_name("name")
                        if mn:
                            methods.append(_get_node_text(mn, source))
            classes.append(ClassInfo(
                name=cls_name,
                start_line=node.start_point[0] + 1,
                end_line=node.end_point[0] + 1,
                methods=methods,
            ))

        # Import statements
        elif node.type == "import_statement":
            module = ""
            names = []
            for child in node.children:
                if child.type == "import_clause":
                    # Handle default import: import X from 'module'
                    if child.child_by_field_name("value"):
                        module = _get_node_text(child.child_by_field_name("value"), source).strip("'\"")
                    # Handle named imports: import { X, Y } from 'module'
                    named = child.child_by_field_name("name")
                    if named:
                        if named.type == "identifier":
                            names.append(_get_node_text(named, source))
                        elif named.type == "named_imports":
                            for spec in named.children:
                                if spec.type == "import_specifier":
                                    n = spec.child_by_field_name("name")
                                    if n:
                                        names.append(_get_node_text(n, source))
            if module or names:
                imports.append(ImportInfo(module=module, names=names, line=node.start_point[0] + 1))

        for child in node.children:
            walk(child, depth + 1)

    walk(tree_root)
    return functions, classes, imports


def parse_code(source_code: str, file_extension: str) -> ASTParseResult:
    """Parse source code using tree-sitter and return structured AST info."""
    ext = file_extension.lower() if file_extension.startswith(".") else f".{file_extension.lower()}"
    language = LANGUAGE_MAP.get(ext)

    if language is None:
        return ASTParseResult(language="unknown", parse_error=True)

    lang_name = "python" if ext == ".py" else "javascript"
    parser = Parser(language)
    source_bytes = source_code.encode("utf-8")
    tree = parser.parse(source_bytes)

    result = ASTParseResult(language=lang_name, parse_error=tree.root_node.has_error)

    if lang_name == "python":
        result.functions, result.classes, result.imports = _extract_python(
            tree.root_node, source_bytes
        )
    elif lang_name == "javascript":
        result.functions, result.classes, result.imports = _extract_javascript(
            tree.root_node, source_bytes
        )

    return result


def parse_diff_files(file_diffs: list) -> dict[str, ASTParseResult]:
    """Parse multiple FileDiff objects and return a map of filename -> ASTParseResult."""
    results: dict[str, ASTParseResult] = {}
    for fd in file_diffs:
        ext = Path(fd.filename).suffix
        if ext in LANGUAGE_MAP and fd.added_code:
            results[fd.filename] = parse_code(fd.added_code, ext)
    return results
