"""CartoSym CSS Parser module.

This module provides the main parsing functionality for CartoSym CSS files.
"""

from __future__ import annotations

import logging
import re
from pathlib import Path
from typing import Any

from antlr4 import CommonTokenStream, InputStream, ParseTreeWalker, Token
from antlr4.error.ErrorListener import ErrorListener
from antlr4.tree.Tree import ErrorNode, TerminalNode

from pycartosym.exceptions import CartoSymSyntaxError
from pycartosym.models.symbolizers import Fill as ModelFill
from pycartosym.models.symbolizers import Font as ModelFont
from pycartosym.models.symbolizers import Label as ModelLabel
from pycartosym.models.symbolizers import Marker as ModelMarker
from pycartosym.models.symbolizers import Stroke as ModelStroke
from pycartosym.models.symbolizers import Symbolizer as ModelSymbolizer
from pycartosym.models.types import json_unit
from pycartosym.models.value_expressions import VariableRef

from ._literal import join_adjacent_literals
from .ast import Metadata, StyleSheet, StylingRule, StylingRuleList
from .ast import PropertyAssignment as AstPropertyAssignment
from .ast_converter import (
    _IDENTIFIER_RE,
    AstToPydanticConverter,
    _coerce_font_dict,
    _coerce_transform,
    _coerce_unit_scalar,
    _normalize_graphic_element,
    _opacity_value,
    _split_top_level,
    convert_ast_to_pydantic,
    split_property_block,
)
from .cql2.from_text import ExpressionParser
from .cql2.model import (
    BinaryOperationExpression,
    ConstantExpression,
    Expression,
    IdentifierExpression,
    InstanceExpression,
    MemberAccessExpression,
    Selector,
    StringExpression,
)
from .cql2.to_json import (
    convert_literal_value,
    convert_numeric_expression_value,
    convert_property_expression,
    expression_to_json,
    post_process_selector,
)
from .grammar.generated import (
    CartoSymCSSGrammar,
    CartoSymCSSGrammarListener,
    CartoSymCSSLexer,
)
from .models import Style

logger = logging.getLogger(__name__)

_NULL_VALUE_RE = re.compile(r"null", re.IGNORECASE)


def _boolean_value(text: str) -> Any:
    """A boolean property value: ``true``/``false``, or a boolean expression."""
    stripped = text.strip()
    if stripped.lower() in ("true", "false"):
        return stripped.lower() == "true"
    try:
        expr = ExpressionParser._parse_expression_text(stripped)
        return post_process_selector(expression_to_json(expr))
    except Exception:  # noqa: BLE001 - keep the source text rather than lose it
        logger.warning("boolean expression parse failed: %r", stripped)
        return stripped


_EMPTY_OBJECT_RE = re.compile(r"\{\s*\}")
_EMPTY_ELEMENTS_RE = re.compile(r"\{\s*elements\s*:\s*\[\s*\]\s*;?\s*\}")


def _empty_form(value: str | None) -> str | None:
    """Classify a ``marker`` / ``label`` value that carries no graphic.

    Returns ``"null"`` for ``null`` (unsets the default), ``"empty"`` for ``{ }``
    (the default again, replacing an inherited value), ``"no-elements"`` for
    ``{ elements: [] }`` (no graphic), and ``None`` for anything else.
    """
    text = (value or "").strip().rstrip(";").strip()
    if _NULL_VALUE_RE.fullmatch(text):
        return "null"
    if _EMPTY_OBJECT_RE.fullmatch(text):
        return "empty"
    if _EMPTY_ELEMENTS_RE.fullmatch(text):
        return "no-elements"
    return None


def _map_color(text: str) -> Any:
    """The colour of a map entry: ``r g b`` (0-255) or a hex / named colour."""
    parts = text.split()
    if len(parts) == 3:
        return [int(part) for part in parts]
    if len(parts) == 1:
        return parts[0]
    raise ValueError(text)


def _parse_value_map(prop_value: str, name: str, second: Any) -> Any:
    """Parse a ``colorMap`` / ``opacityMap`` array into CartoSym-JSON entries.

    An entry is a tuple (``0 #FFFFB2``, ``0 255 255 178``, ``0 0.5``), which
    cannot hold a string, or an instance with inferred members
    (``{0, #FFFFB2, 'low'}``), whose optional third member is the entry's
    ``name`` for the legend (/req/coverage/color-map). An entry read neither
    way raises rather than leaving a schema-invalid placeholder.
    """
    value = prop_value.strip()
    if not (value.startswith("[") and value.endswith("]")):
        return {"raw_value": prop_value}
    entries: list = []
    for segment in _split_top_level(value[1:-1].strip()):
        try:
            if segment.startswith("{") and segment.endswith("}"):
                members = split_property_block(segment[1:-1])
                if len(members) not in (2, 3):
                    raise ValueError(segment)
                entry = [float(members[0]), second(members[1])]
                if len(members) == 3:
                    label = members[2]
                    if not (len(label) >= 2 and label[0] == label[-1] == "'"):
                        raise ValueError(segment)
                    entry.append(label[1:-1].replace("''", "'"))
            else:
                head, _, rest = segment.partition(" ")
                entry = [float(head), second(rest.strip())]
        except ValueError:
            raise ValueError(
                f"{name}: cannot read the entry {segment!r} (expected "
                "'value color', 'value opacity' or '{value, color, 'name'}')"
            ) from None
        entries.append(entry)
    return entries


def _vendor_value(text: str, expr_ctx: Any = None) -> Any:
    """A vendor property's value: a literal, a unit value or an expression."""
    value = text.strip()
    if value in ("true", "false"):
        return value == "true"
    if len(value) >= 2 and value[0] == value[-1] == "'":
        return value[1:-1].replace("''", "'")
    return _coerce_unit_scalar(value, expr_ctx)


def _outermost(ctx: Any, kind: type) -> list[Any]:
    """Nodes of *kind* below *ctx*, not looking inside those found."""
    found: list[Any] = []
    stack = list(reversed(list(ctx.getChildren())))
    while stack:
        node = stack.pop()
        if isinstance(node, kind):
            found.append(node)
        elif not isinstance(node, TerminalNode):
            stack.extend(reversed(list(node.getChildren())))
    return found


class _IterativeParseTreeWalker(ParseTreeWalker):
    """Walk a parse tree without recursion.

    The stock walker recurses once per tree level. The grammar nests the
    styling rule list one level per rule, so a style of about a thousand rules
    would exceed the recursion limit.
    """

    def walk(self, listener, t):
        """Send the enter, visit and exit events of ``t`` and its descendants."""
        stack = [(t, False)]
        while stack:
            node, done = stack.pop()
            if isinstance(node, ErrorNode):
                listener.visitErrorNode(node)
            elif isinstance(node, TerminalNode):
                listener.visitTerminal(node)
            elif done:
                self.exitRule(listener, node)
            else:
                self.enterRule(listener, node)
                stack.append((node, True))
                stack.extend((c, False) for c in reversed(list(node.getChildren())))


class _CollectingErrorListener(ErrorListener):
    """ANTLR error listener that accumulates syntax errors.

    Errors are collected instead of printed to stderr, so
    :meth:`CartoSymParser.parse_string` can raise a single
    :class:`CartoSymSyntaxError`.
    """

    def __init__(self) -> None:
        super().__init__()
        self.errors: list[str] = []
        self.error_tuples: list[tuple[int, int, str]] = []

    def syntaxError(self, recognizer, offendingSymbol, line, column, msg, e):
        self.errors.append(f"line {line}:{column} {msg}")
        self.error_tuples.append((line, column, msg))


def _z_order_value(text: str) -> int | float | dict | None:
    """Parse a ``zOrder`` value: an integer, or an expression as CQL2-JSON."""
    try:
        return int(text)
    except ValueError:
        pass
    expr = convert_property_expression(text)
    if expr is None and _IDENTIFIER_RE.match(text.strip()):
        return {"property": text.strip()}
    if expr is None:
        logger.warning("zOrder: cannot parse %r, ignored", text)
    return expr


# CartoSym-CSS stroke property -> Stroke model attribute.
_STROKE_TEXT_PROPERTIES = {"cap": "cap", "join": "join"}
_COLOR_CHANNEL_KEYS = ("r", "g", "b")
# ``center`` is the name in the specification; ``centerLine`` is the older
# one, still read.
_STROKE_STYLING_PROPERTIES = {
    "casing": "casing",
    "center": "center_line",
    "centerLine": "center_line",
}

# Members of `fill: {...}` / `stroke: {...}` that are read; any other one is
# reported and ignored. `alter` is handled by the caller.
_VARIABLE_REF_RE = re.compile(r"@([A-Za-z_][A-Za-z0-9_]*)")

_FILL_PROPERTIES = frozenset(
    {"alter", "color", "opacity", "hatch", "randomDots", "stipple", "pattern"}
)
_STROKE_PROPERTIES = frozenset(
    {
        "alter",
        "color",
        "width",
        "opacity",
        "dashPattern",
        "dashOffset",
        "patternGap",
        "patternInitialGap",
        "pattern",
        *_STROKE_TEXT_PROPERTIES,
        *_STROKE_STYLING_PROPERTIES,
    }
)


def _dash_pattern(text: str) -> list[Any] | None:
    """Parse a ``dashPattern`` value, a tuple (``5 5``) or an array (``[2, 1]``).

    A length is a non-negative number in pixels, or a ``{unit: value}`` dict
    when it carries a unit (``8 px``, ``1 mm``). Returns ``None`` (with a
    warning) for anything else, so the pattern is not dropped without a trace.
    """
    tokens = text.strip().strip("[]()").replace(",", " ").split()
    values: list[Any] = []
    for token in tokens:
        try:
            number = float(token)
        except ValueError:
            if not values or isinstance(values[-1], dict):
                values = []
                break
            values[-1] = {json_unit(token): values[-1]}  # a unit follows its number
            continue
        if number < 0:
            values = []
            break
        values.append(int(number) if number.is_integer() else number)
    if not values or any(isinstance(v, float) for v in values):
        # a bare length is a whole number of pixels
        logger.warning("stroke.dashPattern: cannot parse %r, ignored", text)
        return None
    return values


def _stroke_styling(inner: dict) -> dict:
    """Coerce a ``casing`` / ``center`` block's text values (``StrokeStyling``)."""
    ctx_map = inner.get("_expr_ctx", {})
    out: dict = {}
    for key, value in inner.items():
        if key == "color":
            out[key] = convert_literal_value(value)
        elif key == "width":
            out[key] = convert_numeric_expression_value(value, ctx_map.get(key))
        elif key == "opacity":
            out[key] = _opacity_value(value)
        elif key == "cap":
            out[key] = value.strip()
    return out


def _stipple_value(text: str) -> Any:
    """A stipple: ``[ #88888888, ... ]`` (32 rows), a name, or an expression."""
    value = text.strip()
    if value.startswith("[") and value.endswith("]"):
        rows: list[Any] = []
        for item in value[1:-1].split(","):
            item = item.strip()
            if item.startswith(("#", "0x", "0X")):
                rows.append(
                    int(item.lstrip("#").removeprefix("0x").removeprefix("0X"), 16)
                )
            else:
                rows.append(int(item))
        return rows
    if _IDENTIFIER_RE.fullmatch(value):
        return value  # a stipple name
    return convert_property_expression(value) or value


def _marker_placement(raw: dict | None) -> dict | None:
    """A marker's ``placement: { at: [ vertices ] }`` as a dict, or ``None``."""
    if raw is None:
        return None
    placement: dict = {}
    at = raw.get("at")
    if at is not None:
        names = at.strip()
        if _NULL_VALUE_RE.fullmatch(names):
            placement["at"] = None  # placed nowhere, unlike an absent ``at``
            return placement
        if names.startswith("[") and names.endswith("]"):
            names = names[1:-1]
        placement["at"] = [name.strip() for name in names.split(",") if name.strip()]
    return placement


def _strip_comments(text: str) -> str:
    """Remove ``//`` and ``/* */`` comments from *text*, outside string literals.

    The lexer sends comments to a hidden channel, so one can stand anywhere
    between tokens, but the source text of a value still holds it. A block
    comment is replaced by a space and a line comment stops at the line end.
    """
    out: list[str] = []
    i, n = 0, len(text)
    while i < n:
        ch = text[i]
        if ch in ("'", '"'):
            end = text.find(ch, i + 1)
            end = n if end == -1 else end + 1
            out.append(text[i:end])
            i = end
        elif text.startswith("/*", i):
            end = text.find("*/", i + 2)
            out.append(" ")
            i = n if end == -1 else end + 2
        elif text.startswith("//", i):
            end = text.find("\n", i)
            i = n if end == -1 else end
        else:
            out.append(ch)
            i += 1
    return "".join(out)


def _source_text(ctx: Any) -> str:
    """The source text of *ctx*, spaces kept and comments removed."""
    return _strip_comments(
        ctx.start.getInputStream().getText(ctx.start.start, ctx.stop.stop)
    )


def _strip_inline_comment(s: str) -> str:
    """Strip a ``//`` line comment from *s*, outside quoted string literals.

    Quoted literals are skipped so URLs like ``'http://...'`` stay intact.
    """
    result = []
    i = 0
    while i < len(s):
        ch = s[i]
        if ch in ("'", '"'):
            # Consume the whole quoted literal without treating // as a comment.
            quote = ch
            result.append(ch)
            i += 1
            while i < len(s) and s[i] != quote:
                result.append(s[i])
                i += 1
            if i < len(s):
                result.append(s[i])  # closing quote
                i += 1
        elif ch == "/" and i + 1 < len(s) and s[i + 1] == "/":
            break  # everything from here onwards is a comment
        else:
            result.append(ch)
            i += 1
    return "".join(result).rstrip()


def _comment_text(raw: str) -> str:
    """Return the text of a ``//`` or ``/* */`` comment token, delimiters removed."""
    body = raw[2:-2] if raw.startswith("/*") else raw[2:]
    return "\n".join(line.strip() for line in body.splitlines()).strip()


def _leading_comment(ctx) -> str | None:
    """Return the comment(s) on the lines just before *ctx*, joined by newlines.

    The grammar sends comments to a hidden channel, so they are read back
    from the token stream. A comment that follows other code on the same
    line (``a: 1; // note``) belongs to that code, not to what comes next,
    and is left out. Returns ``None`` when there is none.
    """
    parser = getattr(ctx, "parser", None)
    if parser is None or ctx.start is None:
        return None
    stream = parser.getTokenStream()
    hidden = stream.getHiddenTokensToLeft(ctx.start.tokenIndex)
    if not hidden:
        return None
    first = hidden[0].tokenIndex
    prev = stream.get(first - 1) if first > 0 else None
    prev_end_line = prev.line + prev.text.count("\n") if prev is not None else 0
    texts = [
        _comment_text(t.text)
        for t in hidden
        if t.channel == CartoSymCSSLexer.COMMENTS and t.line != prev_end_line
    ]
    return "\n".join(t for t in texts if t) or None


def _merge_metadata(earlier: list[Metadata], later: list[Metadata]) -> list[Metadata]:
    """Metadata lines of two style sheets merged, those of *later* last.

    A property with one value takes the one set last; the others keep all.
    """

    def _single(key: str) -> str | None:
        key = "description" if key == "abstract" else key
        return key if key in ("id", "title", "description") else None

    replaced = {_single(m.key) for m in later} - {None}
    return [m for m in earlier if _single(m.key) not in replaced] + later


class CartoSymParser:
    """Main parser class for CartoSym CSS files."""

    def __init__(self, log_level: str = "INFO", inline_includes: bool = False):
        """Initialize the parser.

        Args:
            log_level: Logging level name.
            inline_includes: Merge the rules and variables of ``.include``d
                files into the result. By default (``False``) the include
                paths are kept in ``StyleSheet.includes``, for ``$include``.
        """
        self.logger = self._configure_logging(log_level)
        self.inline_includes = inline_includes

    def _configure_logging(self, log_level: str) -> logging.Logger:
        """Configure logging based on the provided log level."""
        logging.basicConfig(
            level=getattr(logging, log_level.upper(), "INFO"),
            format="%(asctime)s - %(levelname)s - %(message)s",
            datefmt="%Y-%m-%d %H:%M:%S",
        )
        return logging.getLogger(__name__)

    # Regex matching  .include 'path'  or  .include "path"
    _INCLUDE_RE = re.compile(r"^\s*\.include\s+['\"](.+?)['\"]\s*$", re.MULTILINE)

    def parse_file(self, file_path: str | Path) -> StyleSheet:
        """Parse a CartoSym CSS file and return an AST.

        Each `.include` directive is resolved relative to the including file
        and parsed on its own (a missing file or a circular include raises).
        With ``inline_includes`` its metadata, variables, controls and rules are placed
        before the including file's own (so its rules come first in the
        cascade, and a variable or a title set later wins); otherwise only the
        paths are recorded in
        ``StyleSheet.includes``.
        """
        file_path = Path(file_path).resolve()

        if not file_path.exists():
            raise FileNotFoundError(f"File not found: {file_path}")

        return self._parse_file(file_path, (file_path,))

    def _parse_file(self, file_path: Path, ancestors: tuple[Path, ...]) -> StyleSheet:
        """Parse *file_path*, merging the stylesheets it includes.

        Args:
            file_path: Absolute path of the file to parse.
            ancestors: Files currently being included (cycle detection).

        Raises:
            FileNotFoundError: If an included file does not exist.
            ValueError: If a circular include is detected.
        """
        self.logger.info(f"Parsing file: {file_path}")

        with open(file_path, encoding="utf-8") as file:
            content = file.read()

        sheet = self.parse_string(content)
        include_paths = sheet.includes

        included_variables = []
        included_rules = []
        included_metadata: list[Metadata] = []
        included_controls: dict[str, dict[str, Any]] = {}
        for rel_path in include_paths:
            abs_path = (file_path.parent / rel_path).resolve()
            if not abs_path.exists():
                raise FileNotFoundError(
                    f"Included file not found: '{rel_path}' "
                    f"(resolved to {abs_path})"
                )
            if abs_path in ancestors:
                raise ValueError(
                    f"Circular include detected: '{rel_path}' "
                    f"(resolved to {abs_path})"
                )
            child = self._parse_file(abs_path, (*ancestors, abs_path))
            included_variables.extend(child.inherited_variables + child.variables)
            included_metadata = _merge_metadata(included_metadata, child.metadata)
            included_controls.update(child.variable_controls)
            if child.styling_rules:
                included_rules.extend(child.styling_rules.rules)

        if not self.inline_includes:
            sheet.inherited_variables = included_variables
            return sheet
        sheet.includes = []
        sheet.metadata = _merge_metadata(included_metadata, sheet.metadata)
        sheet.variable_controls = included_controls | sheet.variable_controls
        if included_variables:
            sheet.variables = included_variables + sheet.variables
        if included_rules:
            own_rules = sheet.styling_rules.rules if sheet.styling_rules else []
            sheet.styling_rules = StylingRuleList(included_rules + own_rules)
        return sheet

    def parse_file_to_pydantic(self, file_path: str | Path) -> Style:
        """Parse a CartoSym CSS file and return a Pydantic Style model."""
        ast_stylesheet = self.parse_file(file_path)
        return convert_ast_to_pydantic(ast_stylesheet)

    def parse_string_to_pydantic(self, content: str) -> Style:
        """Parse a CartoSym CSS string and return a Pydantic Style model."""
        ast_stylesheet = self.parse_string(content)
        return convert_ast_to_pydantic(ast_stylesheet)

    def parse_string(self, content: str) -> StyleSheet:
        """Parse a CartoSym CSS string and return an AST.

        `.include` lines are not resolved here (there is no file context): the
        paths are returned in ``StyleSheet.includes``.

        Raises:
            CartoSymSyntaxError: if the lexer or parser reports any syntax
                error (rather than returning a partially-built tree).
        """
        include_paths = self._INCLUDE_RE.findall(content)
        content = self._INCLUDE_RE.sub("", content)
        error_listener = _CollectingErrorListener()

        input_stream = InputStream(content)
        lexer = CartoSymCSSLexer(input_stream)
        lexer.removeErrorListeners()
        lexer.addErrorListener(error_listener)

        stream = CommonTokenStream(lexer)
        parser = CartoSymCSSGrammar(stream)
        parser.removeErrorListeners()
        parser.addErrorListener(error_listener)

        tree = parser.styleSheet()

        # The grammar's start rule has no EOF, so ANTLR stops silently at the
        # first construct it cannot continue from and drops the rest.
        trailing = stream.LT(1)
        if trailing.type != Token.EOF:
            error_listener.syntaxError(
                parser,
                trailing,
                trailing.line,
                trailing.column,
                f"unexpected input {trailing.text!r}, the rest of the "
                "stylesheet was not parsed (variables must come before rules)",
                None,
            )

        # The lexer's HEX_LITERAL accepts any number of digits, so `#57510`
        # would otherwise pass through as an unreadable colour.
        for token in stream.tokens:
            if token.type == CartoSymCSSLexer.HEX_LITERAL and (
                len(token.text) - 1 not in (3, 6, 8)
            ):
                error_listener.syntaxError(
                    parser,
                    token,
                    token.line,
                    token.column,
                    f"invalid hexadecimal colour {token.text!r}, expected #RGB, "
                    "#RRGGBB or #RRGGBBAA",
                    None,
                )

        if error_listener.errors:
            raise CartoSymSyntaxError(
                error_listener.errors, error_tuples=error_listener.error_tuples
            )

        # Create listener and walk the tree
        listener = CartoSymStyleSheetListener()
        _IterativeParseTreeWalker().walk(listener, tree)
        # enterStyleSheet always assigns listener.stylesheet during the walk.
        assert listener.stylesheet is not None
        # Post-process AST to merge orphaned marker.elements[N] assignments
        self._merge_marker_elements(listener.stylesheet)
        listener.stylesheet.includes = include_paths
        return listener.stylesheet

    def _merge_marker_elements(self, stylesheet):
        """No-op hook for ``marker.elements[N]`` overrides.

        Such overrides are now kept in their own rule as indexed Markers
        and written back as ``marker.elements[N]: Type { ... }`` by the
        CSCSS writer.
        """
        return


class CartoSymStyleSheetListener(CartoSymCSSGrammarListener):
    """ANTLR listener that builds a :class:`~pycartosym.ast.StyleSheet`.

    Walks the ``CartoSymCSSGrammar`` parse tree and accumulates rules,
    selectors, symbolizers and metadata onto :attr:`stylesheet`.
    """

    _in_variable_control = False

    def _handle_object_property(
        self, prop_name: str, prop_value: str, symbolizer, expr_ctx=None
    ):
        """Handle object literal property assignments.

        E.g. ``fill: {color: gray; opacity: 0.5}``.

        *expr_ctx* (the assignment's ANTLR expression context, when
        available) lets the ``fill`` branch extract ``hatch``/``randomDots``/
        ``stipple``/``pattern`` sub-blocks structurally instead of only the
        flat ``properties`` dict built below.
        """
        # Remove outer braces and strip whitespace
        content = prop_value.strip()
        if content.startswith("{") and content.endswith("}"):
            content = content[1:-1].strip()
        else:
            content = content.strip()
        properties: dict = {}
        if content:
            parts = split_property_block(content)
            for part in parts:
                # A part may start with a comment line when the previous ; was
                # followed by an inline comment and the actual property is on the
                # next line.
                lines_in_part = part.split("\n")
                start_idx = None
                for i, line in enumerate(lines_in_part):
                    stripped = line.strip()
                    if stripped and not stripped.startswith("//"):
                        start_idx = i
                        break
                if start_idx is None:
                    continue
                effective = "\n".join(lines_in_part[start_idx:]).strip()
                first_nl = effective.find("\n")
                if first_nl == -1:
                    first_line, rest = effective, ""
                else:
                    first_line, rest = effective[:first_nl], effective[first_nl:]
                if "//" in first_line:
                    first_line = first_line.split("//")[0].strip()
                part = (first_line + rest).strip()
                if not part:
                    continue
                if ":" in part:
                    key, value = part.split(":", 1)
                    key_stripped = key.strip()
                    if key_stripped:
                        v = value.strip()
                        # Special handling for position: 0 0;
                        if key_stripped == "position" and isinstance(v, str):
                            parts_v = v.split()
                            if len(parts_v) == 2:
                                try:
                                    x = (
                                        float(parts_v[0])
                                        if "." in parts_v[0]
                                        else int(parts_v[0])
                                    )
                                    y = (
                                        float(parts_v[1])
                                        if "." in parts_v[1]
                                        else int(parts_v[1])
                                    )
                                    properties[key_stripped] = {"x": x, "y": y}
                                except Exception:
                                    properties[key_stripped] = v
                            else:
                                properties[key_stripped] = v
                        else:
                            properties[key_stripped] = v
        # Assign properties to the appropriate symbolizer attribute
        prop_name_lower = prop_name.lower()
        if prop_name_lower == "fill":
            if not symbolizer.fill:
                symbolizer.fill = ModelFill()
            for k, v in properties.items():
                if k == "color":
                    symbolizer.fill.color = v
                elif k == "opacity":
                    symbolizer.fill.opacity = _opacity_value(v)
                elif k in ("hatch", "randomDots") and expr_ctx is not None:
                    inner = self._extract_top_level_dict_value(expr_ctx, k)
                    if inner is not None:
                        ctx_map = inner.pop("_expr_ctx", {})
                        for field, field_v in inner.items():
                            inner[field] = _coerce_unit_scalar(
                                field_v, ctx_map.get(field)
                            )
                        attr = "random_dots" if k == "randomDots" else k
                        setattr(symbolizer.fill, attr, inner)
                elif k == "stipple":
                    symbolizer.fill.stipple = _stipple_value(v)
                elif k == "pattern" and expr_ctx is not None:
                    el = self._extract_top_level_named_instance(expr_ctx, "pattern")
                    if el is not None:
                        _normalize_graphic_element(el)
                        symbolizer.fill.pattern = el
                elif k not in _FILL_PROPERTIES:
                    # e.g. a gradient (gradient fills are not supported yet)
                    logger.warning("fill.%s: not supported, ignored", k)
        elif prop_name_lower == "stroke":
            if not symbolizer.stroke:
                symbolizer.stroke = ModelStroke()
            for k, v in properties.items():
                if k == "color":
                    symbolizer.stroke.color = v
                elif k == "width":
                    symbolizer.stroke.width = v
                elif k == "opacity":
                    symbolizer.stroke.opacity = _opacity_value(v)
                elif k in _STROKE_TEXT_PROPERTIES:
                    setattr(symbolizer.stroke, _STROKE_TEXT_PROPERTIES[k], v)
                elif k == "dashPattern":
                    symbolizer.stroke.dash_pattern = _dash_pattern(v)
                elif k == "dashOffset":
                    symbolizer.stroke.dash_offset = _coerce_unit_scalar(v, expr_ctx)
                elif k in ("patternGap", "patternInitialGap"):
                    attr = "pattern_gap" if k == "patternGap" else "pattern_initial_gap"
                    setattr(symbolizer.stroke, attr, _coerce_unit_scalar(v))
                elif k == "pattern" and expr_ctx is not None:
                    el = self._extract_top_level_named_instance(expr_ctx, "pattern")
                    if el is not None:
                        _normalize_graphic_element(el)
                        symbolizer.stroke.pattern = el
                elif k in _STROKE_STYLING_PROPERTIES and expr_ctx is not None:
                    inner = self._extract_top_level_dict_value(expr_ctx, k)
                    if inner is not None:
                        setattr(
                            symbolizer.stroke,
                            _STROKE_STYLING_PROPERTIES[k],
                            _stroke_styling(inner),
                        )
                elif k not in _STROKE_PROPERTIES:
                    logger.warning("stroke.%s: not supported, ignored", k)
        elif prop_name_lower == "zorder" or prop_name_lower == "z_order":
            symbolizer.z_order = _z_order_value(
                str(properties.get("zOrder", properties.get("z_order", 0)))
            )
        elif prop_name_lower == "hillshading" or prop_name_lower == "hill_shading":
            symbolizer.hill_shading = self._parse_hill_shading_object(properties)
        else:
            # For unknown object properties, try to attach the dict.
            # Silently skip if the Pydantic model rejects the attribute
            # (e.g. 'image' from a nested Image{…} class block).
            try:
                setattr(symbolizer, prop_name, properties)
            except Exception:
                pass

    def _handle_marker_element_property(self, element_dict, key, value):
        v = value.strip()
        if key == "position" and isinstance(v, str):
            parts_v = v.split()
            if len(parts_v) == 2:
                try:
                    x = float(parts_v[0]) if "." in parts_v[0] else int(parts_v[0])
                    y = float(parts_v[1]) if "." in parts_v[1] else int(parts_v[1])
                    element_dict[key] = {"x": x, "y": y}
                    return
                except Exception:
                    pass
        element_dict[key] = v

    def __init__(self) -> None:
        """Initialise the listener with empty stylesheet and rule state."""
        self.stylesheet: StyleSheet | None = None
        self.current_rule: StylingRule | None = None
        self.current_assignments: list = []
        self.rule_stack: list = []  # Stack for nested rules
        self.current_selectors: list = []  # Current selectors being processed
        self._in_object_assignment_stack: list = []

    # -- ANTLR tree traversal helpers for structured extraction --

    @staticmethod
    def _collect_inferred_assignments(pai_list_ctx):
        """Flatten a left-recursive ``PropertyAssignmentInferredListContext``.

        Returns the ``PropertyAssignmentInferredContext`` nodes in source
        order.
        """
        if pai_list_ctx is None:
            return []
        items = []
        node = pai_list_ctx
        while node is not None:
            pai = node.propertyAssignmentInferred()
            if pai:
                items.append(pai)
            node = node.propertyAssignmentInferredList()
        items.reverse()
        return items

    @staticmethod
    def _collect_array_elements(array_elements_ctx):
        """Flatten a left-recursive ``ArrayElementsContext``.

        Returns the ``ExpressionContext`` nodes in source order.
        """
        if array_elements_ctx is None:
            return []
        items = []
        node = array_elements_ctx
        while node is not None:
            expr = node.expression()
            if expr:
                items.append(expr)
            node = node.arrayElements()
        items.reverse()
        return items

    @staticmethod
    def _find_exp_instance(expr_ctx):
        """Find the ExpInstanceContext under a (labelled) expression alternative."""
        if expr_ctx is None:
            return None
        if isinstance(expr_ctx, CartoSymCSSGrammar.InstanceExprContext):
            return expr_ctx.expInstance()
        # Parenthesised wrapper: `( <instance> )`
        if isinstance(expr_ctx, CartoSymCSSGrammar.ParenExprContext):
            return CartoSymStyleSheetListener._find_exp_instance(expr_ctx.expression())
        return None

    @staticmethod
    def _expression_source_text(expr_ctx):
        """Get the original source text for an expression, preserving spaces.

        Surrounding quotes from CSCSS string literals (``'...'`` / ``"..."``)
        are stripped so that the value contains only the payload.
        """
        if expr_ctx is None:
            return ""
        text = _source_text(expr_ctx)
        # Strip CSCSS string-literal quotes (single or double)
        joined = join_adjacent_literals(text, unescape=False)
        if joined is not None:
            return joined
        if len(text) >= 2 and text[0] == text[-1] and text[0] in ("'", '"'):
            text = text[1:-1]
        return text

    @classmethod
    def _extract_element_from_instance(cls, exp_instance_ctx) -> dict:
        """Extract a single element dict from an ``ExpInstanceContext``.

        For example ``Dot { size: 10 px; color: white }``.

        Each leaf key's raw source text is stored as usual, but its ANTLR
        expression context is *also* kept, under a private ``"_expr_ctx"``
        key (one level per nesting, e.g. ``outline: {...}``'s own
        ``"_expr_ctx"``) — otherwise lost once only the text survives. This
        lets downstream numeric coercion
        (``ast_converter.py::_coerce_unit_scalar``/``_coerce_shape_style_dict``)
        fall back to parsing a numeric expression (e.g. ``viz.sd / 1000``,
        OGC issue #115) instead of leaving an opaque string, the same way
        the single dotted-override ``stroke.width: <expr>;`` already does.
        ``ast_converter.py`` pops ``"_expr_ctx"`` back out before the dict
        reaches the final Pydantic model — it must never leak into output.
        """
        ident = exp_instance_ctx.IDENTIFIER()
        result = {"type": ident.getText()} if ident else {}
        pai_list = exp_instance_ctx.propertyAssignmentInferredList()
        if pai_list is None:
            return result
        ctx_map: dict = {}
        comments: list[str] = []
        for pai in cls._collect_inferred_assignments(pai_list):
            pa = pai.propertyAssignment()
            if pa is None:
                continue
            if comment := _leading_comment(pa):
                comments.append(comment)
            key = pa.lhValue().getText()
            expr = pa.expression()
            # Nested object? (e.g. font: { ... } or image: { ... })
            nested_ei = cls._find_exp_instance(expr) if expr else None
            if nested_ei is not None and nested_ei.IDENTIFIER() is None:
                # Anonymous nested object → recurse into its properties
                inner = {}
                inner_ctx_map: dict = {}
                inner_list = nested_ei.propertyAssignmentInferredList()
                if inner_list is not None:
                    for inner_pai in cls._collect_inferred_assignments(inner_list):
                        inner_pa = inner_pai.propertyAssignment()
                        if inner_pa:
                            inner_key = inner_pa.lhValue().getText()
                            inner_expr = inner_pa.expression()
                            inner[inner_key] = cls._expression_source_text(inner_expr)
                            inner_ctx_map[inner_key] = inner_expr
                if inner:
                    if inner_ctx_map:
                        inner["_expr_ctx"] = inner_ctx_map
                    result[key] = inner
                else:
                    # Braced but with no `key: value` pairs at all — e.g. a
                    # bare comma-separated list like "{ center, middle }"
                    # for `alignment`, where each entry is an "inferred"
                    # (keyless) assignment. Keep the raw source text instead
                    # of an empty dict, so downstream string-based coercion
                    # (see _normalize_graphic_element in ast_converter.py)
                    # can still parse it.
                    result[key] = cls._expression_source_text(expr)
            elif nested_ei is not None and nested_ei.IDENTIFIER() is not None:
                # Named nested instance (rare) → recurse
                result[key] = cls._extract_element_from_instance(nested_ei)
            elif key == "elements" and (nested := cls._graphics_from_array(expr)):
                # A multi graphic inside a multi graphic: its own graphics
                result[key] = nested
            else:
                result[key] = cls._expression_source_text(expr)
                ctx_map[key] = expr
        if ctx_map:
            result["_expr_ctx"] = ctx_map
        if comments:
            result["$comment"] = "\n".join(comments)
        return result

    @classmethod
    def _graphics_from_array(cls, arr_expr) -> list | None:
        """Extract the graphics of an array expression (``[ Dot {...}, ... ]``).

        Returns ``None`` when *arr_expr* is not an array.
        """
        if not isinstance(arr_expr, CartoSymCSSGrammar.ArrayExprContext):
            return None
        exp_arr = arr_expr.expArray()
        if exp_arr is None:
            return None
        elements = []
        for elem_expr in cls._collect_array_elements(exp_arr.arrayElements()):
            elem_ei = cls._find_exp_instance(elem_expr)
            if elem_ei is not None:
                elements.append(cls._extract_element_from_instance(elem_ei))
        return elements

    @classmethod
    def _extract_elements_from_antlr(cls, expr_ctx) -> list:
        """Extract marker/label elements from an ANTLR ExpressionContext.

        Handles two patterns:
        1. ``{ elements: [ Dot{...}, Image{...} ] }`` — anonymous instance with
           an ``elements`` property containing an array of named instances.
        2. ``Dot { size: 10 px; color: white }`` — single named instance
           (used for ``marker.elements[N]: ...`` overrides).

        Returns a list of dicts with ``type`` and property keys.
        """
        ei = cls._find_exp_instance(expr_ctx)
        if ei is None:
            return []

        ident = ei.IDENTIFIER()

        if ident is not None:
            # Named instance (e.g. Dot{...}, Text{...}, Image{...})
            return [cls._extract_element_from_instance(ei)]

        # Anonymous instance { elements: [...] } — find the elements property
        pai_list = ei.propertyAssignmentInferredList()
        if pai_list is None:
            return []

        for pai in cls._collect_inferred_assignments(pai_list):
            pa = pai.propertyAssignment()
            if pa is None:
                continue
            if pa.lhValue().getText() == "elements":
                elements = cls._graphics_from_array(pa.expression())
                if elements is None:
                    continue
                return elements
        return []

    @classmethod
    def _extract_top_level_dict_value(cls, expr_ctx, key: str) -> dict | None:
        """Find ``key: {...}`` at the top level of an anonymous ``{...}`` block.

        E.g. ``label: { elements: [...]; placement: {...} }`` — returns
        ``placement``'s properties as a flat dict (each leaf value paired
        with its ANTLR expression context under ``"_expr_ctx"``, same
        convention as :meth:`_extract_element_from_instance`), or ``None``
        if *key* is absent or isn't an anonymous-object value.
        """
        ei = cls._find_exp_instance(expr_ctx)
        if ei is None:
            return None
        pai_list = ei.propertyAssignmentInferredList()
        if pai_list is None:
            return None
        for pai in cls._collect_inferred_assignments(pai_list):
            pa = pai.propertyAssignment()
            if pa is None or pa.lhValue().getText() != key:
                continue
            return cls._extract_anonymous_dict(pa.expression())
        return None

    @classmethod
    def _extract_anonymous_dict(cls, value_expr) -> dict | None:
        """Properties of an anonymous ``{...}`` value, or ``None`` if it isn't one.

        Same shape as :meth:`_extract_top_level_dict_value`; *value_expr* is
        the ``{...}`` expression itself (e.g. the value of ``stroke.casing:``).
        """
        nested_ei = cls._find_exp_instance(value_expr) if value_expr else None
        if nested_ei is None or nested_ei.IDENTIFIER() is not None:
            return None
        inner: dict = {}
        inner_ctx_map: dict = {}
        inner_list = nested_ei.propertyAssignmentInferredList()
        if inner_list is not None:
            for inner_pai in cls._collect_inferred_assignments(inner_list):
                inner_pa = inner_pai.propertyAssignment()
                if inner_pa:
                    inner_key = inner_pa.lhValue().getText()
                    inner_expr = inner_pa.expression()
                    inner[inner_key] = cls._expression_source_text(inner_expr)
                    inner_ctx_map[inner_key] = inner_expr
        if inner_ctx_map:
            inner["_expr_ctx"] = inner_ctx_map
        return inner

    @classmethod
    def _extract_top_level_named_instance(cls, expr_ctx, key: str) -> dict | None:
        """Find ``key: Type {...}`` at the top level of an anonymous ``{...}`` block.

        E.g. ``fill: { pattern: Dot { size: 4 px } }`` — returns the
        extracted element dict (``type`` + properties, same shape as
        :meth:`_extract_element_from_instance`), or ``None`` if *key* is
        absent or isn't a named-instance value.
        """
        ei = cls._find_exp_instance(expr_ctx)
        if ei is None:
            return None
        pai_list = ei.propertyAssignmentInferredList()
        if pai_list is None:
            return None
        for pai in cls._collect_inferred_assignments(pai_list):
            pa = pai.propertyAssignment()
            if pa is None or pa.lhValue().getText() != key:
                continue
            value_expr = pa.expression()
            nested_ei = cls._find_exp_instance(value_expr) if value_expr else None
            if nested_ei is None or nested_ei.IDENTIFIER() is None:
                return None
            return cls._extract_element_from_instance(nested_ei)
        return None

    def enterStyleSheet(self, ctx):
        """Handle entering a stylesheet rule."""
        self.stylesheet = StyleSheet()

    def enterMetadata(self, ctx):
        """Handle entering metadata."""
        if ctx.IDENTIFIER() and ctx.CHARACTER_LITERAL():
            key = ctx.IDENTIFIER().getText()
            # Remove the outer quotes of the character literal
            token = ctx.CHARACTER_LITERAL().getText()
            value = join_adjacent_literals(token, unescape=False) or token[1:-1]
            # Handle multiline string continuation: '...\n'\n          '...' pattern
            # ANTLR captures adjacent string literals as one token; remove the
            # internal closing/opening quote pair (apostrophe + whitespace + apostrophe)
            import re as _re_meta

            # Adjacent literals ('a' 'b') were joined with nothing added above; a
            # quote with nothing between them is an escaped quote ('it''s').
            value = value.replace("''", "'").replace("\\'", "'")
            # Decode \n and \t escape sequences into real newline/tab chars
            value = value.replace("\\n", "\n").replace("\\t", "\t")
            # Collapse multiple spaces (but not the newlines/tabs above) and strip
            value = _re_meta.sub(r"  +", " ", value).strip()
            metadata = Metadata(key=key, value=value)
            if not self.stylesheet.metadata:
                self.stylesheet.metadata = []
            self.stylesheet.metadata.append(metadata)

    def _variable_instance(self, name: str | None, source: str, expr_ctx) -> Any:
        """The CartoSym-JSON value of a variable holding a fill or a stroke.

        ``@outline = { color: #232323; width: 0.2 m };`` is read as the object
        ``stroke: { ... }`` would hold (opengeospatial/cartographic-symbology
        #275). Which of the two it is comes from its members; color and opacity
        alone mean the same in both. Any other instance stays text, as before.
        """
        keys = {
            part.split(":", 1)[0].strip()
            for part in split_property_block(source.strip()[1:-1])
            if ":" in part
        }
        kind = (
            "stroke"
            if keys <= _STROKE_PROPERTIES
            else "fill" if keys <= _FILL_PROPERTIES else None
        )
        if kind is None or not keys:
            logger.warning(
                "variable @%s: an instance other than a fill or a stroke is "
                "kept as text",
                name,
            )
            return source
        holder = ModelSymbolizer()
        self._handle_object_property(kind, source, holder, expr_ctx)
        converter = AstToPydanticConverter()
        converted = (
            converter._convert_stroke(holder.stroke)
            if kind == "stroke"
            else converter._convert_fill(holder.fill)
        )
        if converted is None:
            return source
        return converted.model_dump(exclude_none=True, by_alias=True)

    def enterVariableDef(self, ctx):
        """Handle entering a variable definition (@var = expr;)."""
        from .ast import Variable as AstVariable

        name = None
        value = None
        var_ctx = ctx.variable()
        if var_ctx and var_ctx.IDENTIFIER():
            name = var_ctx.IDENTIFIER().getText()
        expr_ctx = ctx.expression()
        if expr_ctx:
            value = self._variable_value(name, expr_ctx)
        var = AstVariable(name=name, value=value)
        if self.stylesheet.variables is None:
            self.stylesheet.variables = []
        self.stylesheet.variables.append(var)

    def _variable_value(self, name: str | None, expr_ctx) -> Any:
        """The value a variable, or an option of its control, is given."""
        text = expr_ctx.getText()
        if text.startswith("{") and text.endswith("}"):
            return self._variable_instance(name, _source_text(expr_ctx), expr_ctx)
        if text.startswith("'") and text.endswith("'"):
            return text.strip("'")
        for number in (int, float):
            try:
                return number(text)
            except ValueError:
                pass
        # `3 px`, `@a * 2`...: an expression, not opaque text
        source = _source_text(expr_ctx)
        return convert_property_expression(source) or convert_literal_value(text)

    def enterVariableControl(self, ctx):
        """Read a ``@name { title: '...'; ... };`` block."""
        self._in_variable_control = True
        name = ctx.variable().IDENTIFIER().getText()
        control: dict[str, Any] = {}
        for key, expr_ctx in self._members(ctx):
            if key == "options":
                control[key] = self._control_options(name, expr_ctx)
            else:
                control[key] = self._control_value(name, expr_ctx)
        comment = _leading_comment(ctx)
        if comment:
            control["$comment"] = comment
        self.stylesheet.variable_controls[name] = control

    def exitVariableControl(self, ctx):
        """Leave a variable control block."""
        self._in_variable_control = False

    def _members(self, ctx) -> list[tuple[str, Any]]:
        """The ``name: value`` members written directly in *ctx*."""
        return [
            (member.lhValue().getText(), member.expression())
            for member in _outermost(ctx, CartoSymCSSGrammar.PropertyAssignmentContext)
        ]

    def _control_value(self, name: str, expr_ctx) -> Any:
        """A member of a control: a text with its quotes unescaped, or a value."""
        text = join_adjacent_literals(_source_text(expr_ctx))
        return self._variable_value(name, expr_ctx) if text is None else text

    def _control_options(self, name: str, expr_ctx) -> list[dict[str, Any]]:
        """``[ { value: ...; title: '...' }, ... ]`` as a list of options."""
        options = []
        for element in _outermost(expr_ctx, CartoSymCSSGrammar.ExpressionContext):
            members = self._members(element)
            if not members:
                raise ValueError(
                    f"@{name}: an option is written {{ value: ...; title: '...' }}"
                )
            options.append({k: self._control_value(name, v) for k, v in members})
        return options

    def enterStylingRuleName(self, ctx):
        """Handle entering a ``stylingRuleName`` (``.name 'value'``).

        Fires after ``enterStylingRule``, so ``self.current_rule`` already
        exists.
        """
        if ctx.CHARACTER_LITERAL() and self.current_rule:
            # [1:-1] drops only the outer quotes; ``''`` / ``\'`` is an escaped one
            self.current_rule.styling_rule_name = (
                ctx.CHARACTER_LITERAL()
                .getText()[1:-1]
                .replace("''", "'")
                .replace("\\'", "'")
            )

    def enterStylingRule(self, ctx):
        """Handle entering a styling rule."""
        if self.current_rule:
            self.rule_stack.append(
                {
                    "rule": self.current_rule,
                    "assignments": self.current_assignments.copy(),
                    "selectors": self.current_selectors.copy(),
                    "_pending_marker_element_assignments": (
                        getattr(self, "_pending_marker_element_assignments", {}).copy()
                        if hasattr(self, "_pending_marker_element_assignments")
                        else {}
                    ),
                }
            )
        self.current_rule = StylingRule()
        self.current_rule.comment = _leading_comment(ctx)
        self.current_assignments = []
        self.current_selectors = []
        # Inherit any pending marker element assignments from the parent
        # stack (propagate down)
        if (
            self.rule_stack
            and "_pending_marker_element_assignments" in self.rule_stack[-1]
        ):
            self._pending_marker_element_assignments = self.rule_stack[-1][
                "_pending_marker_element_assignments"
            ].copy()
        else:
            self._pending_marker_element_assignments = {}

    def _inherited_marker_element_type(self, idx: int) -> str | None:
        """Find the type of marker element *idx* set by an enclosing rule.

        ``marker.elements[1].tint: purple`` alters one member of a graphic
        whose ``type`` (``Image``...) the CS-JSON element needs; it is taken
        from the nearest enclosing rule that sets the whole ``marker``.
        """
        for state in reversed(self.rule_stack):
            for assignment in state["assignments"]:
                ctx = getattr(assignment, "_antlr_expr_ctx", None)
                if assignment.property_name != "marker" or ctx is None:
                    continue
                elements = self._extract_elements_from_antlr(ctx)
                if idx < len(elements) and elements[idx].get("type"):
                    return str(elements[idx]["type"])
        return None

    def exitStylingRule(self, ctx):
        """Finalise the current styling rule when its ``stylingRule`` subtree closes."""
        # Always create a new symbolizer for each rule, even if nested
        symbolizer_obj = ModelSymbolizer()
        explicit_symbolizer = None
        # Always collect all property assignments for this rule (for post-processing)
        if self.current_assignments:
            self.current_rule.property_assignments.extend(self.current_assignments)
        # Continue with normal property assignment handling for this rule
        # (import supprimé, on utilise les alias globaux)
        symbolizer_set = False
        if self.current_assignments:
            for assignment in self.current_assignments:
                # Traitement spécial pour symbolizer: Fill { ... }
                if assignment.property_name.strip().lower() == "symbolizer":
                    value = assignment.value.strip()
                    if value.lower().startswith("fill"):
                        # Extraction du bloc Fill { ... }
                        import re

                        m = re.match(r"Fill\s*\{(.*)\}", value, re.DOTALL)
                        if m:
                            props_str = m.group(1)
                            # Parse les propriétés du bloc
                            props = {}
                            for part in props_str.split(";"):
                                if ":" in part:
                                    k, v = part.split(":", 1)
                                    props[k.strip()] = v.strip()
                            fill = ModelFill()
                            if "color" in props:
                                fill.color = props["color"]
                            if "opacity" in props:
                                try:
                                    fill.opacity = float(props["opacity"])
                                except Exception:
                                    pass
                            explicit_symbolizer = ModelSymbolizer(fill=fill)
                            self.current_rule.symbolizer = explicit_symbolizer
                            symbolizer_set = True
                            continue
                    # Autres types de symbolizer à ajouter ici si besoin
                self._handle_property_assignment_enhanced(
                    assignment.property_name,
                    assignment.value,
                    symbolizer_obj,
                    assignment,
                )
        # Si aucune propriété symbolizer explicite, mais symbolizer a été
        # rempli, on l'affecte
        if not symbolizer_set and (
            symbolizer_obj.fill
            or symbolizer_obj.stroke
            or symbolizer_obj.hill_shading
            or symbolizer_obj.z_order
        ):
            self.current_rule.symbolizer = symbolizer_obj
        pending = getattr(self, "_pending_marker_element_assignments", {})
        effective_sym = (
            explicit_symbolizer if explicit_symbolizer is not None else symbolizer_obj
        )
        if pending and effective_sym.marker is not None:
            for idx in sorted(pending):
                logger.warning(
                    "marker.elements[%d]: the rule also sets the whole marker; "
                    "the update of the element is ignored",
                    idx,
                )
            self._pending_marker_element_assignments = {}
        elif pending:
            # One {index, value} entry per updated element, in index order.
            from .models.symbolizers import Marker as PydanticMarker

            updates = []
            for idx in sorted(pending):
                el_props = pending[idx]
                if "type" not in el_props:
                    el_type = self._inherited_marker_element_type(idx)
                    if el_type is not None:
                        el_props = {"type": el_type, **el_props}
                updates.append({"index": idx, "value": el_props})
            effective_sym.marker = PydanticMarker(alter=True, elements=updates)
            self._pending_marker_element_assignments = {}
        # Comments on the lines before the rule's properties describe its symbolizer
        sym_comments = [
            c for a in self.current_assignments if (c := getattr(a, "_comment", None))
        ]
        if sym_comments:
            effective_sym.comment = "\n".join(sym_comments)
        # Attach symbolizer to rule
        self.current_rule.symbolizer = effective_sym
        # Always set selectors, even if only one selector or only conditions
        if self.current_selectors:
            self.current_rule.selectors = self.current_selectors.copy()
            for selector in self.current_selectors:
                if hasattr(selector, "name") and selector.name:
                    self.current_rule.name = selector.name
                    break
        # A nested rule without a selector keeps none: it is the same as
        # removing its curly brackets, which the converters rely on to merge it
        # into its parent (copying the parent's selector made it a refinement).
        # Handle nesting: if we're in a nested rule, add to parent
        if self.rule_stack:
            parent_state = self.rule_stack.pop()
            parent_rule = parent_state["rule"]
            if not hasattr(parent_rule, "nested_rules"):
                parent_rule.nested_rules = []
            parent_rule.nested_rules.append(self.current_rule)
            self.current_rule = parent_rule
            self.current_assignments = parent_state["assignments"]
            self.current_selectors = parent_state["selectors"]
        else:
            if not self.stylesheet.styling_rules:
                self.stylesheet.styling_rules = StylingRuleList(rules=[])
            self.stylesheet.styling_rules.rules.append(self.current_rule)
            self.current_rule = None
            self.current_assignments = []
            self.current_selectors = []

    def enterSelector(self, ctx):
        """Handle entering a selector."""
        # Create a new selector
        selector = Selector()

        # Handle simple name selector
        if ctx.IDENTIFIER():
            raw_name = ctx.IDENTIFIER().getText()
            # Strip surrounding quotes (double or single) from quoted identifiers
            # e.g. "sentinel2-l2a" → sentinel2-l2a
            selector.name = raw_name.strip("\"'")

        # Handle conditional selector [expression]
        # This can be either in the same context or separate
        conditions_found = False

        # Check if this selector context has an expression (for [expr] selectors)
        if (
            hasattr(ctx, "LSBR")
            and ctx.LSBR()
            and hasattr(ctx, "expression")
            and ctx.expression()
        ):
            try:
                # Walk the ANTLR ExpressionContext parse tree directly
                # instead of re-scanning the selector text.
                expr_ctx = ctx.expression()
                # Parse the original text with the CQL2-Text grammar first: the
                # tree walk below mangles quoted-string lists such as
                # ``('water', 'river')``.
                source = _source_text(expr_ctx)
                expr = ExpressionParser._parse_expression_text(source)
                if expr is None:
                    raise ValueError("empty selector expression")
                selector.conditions = [expr]
                conditions_found = True
            except Exception:  # noqa: BLE001 - degrade to a plain text identifier
                expr_text = ctx.expression().getText() if ctx.expression() else ""
                logger.warning("selector expression parse failed: %r", expr_text)
                selector.conditions = [IdentifierExpression(name=expr_text)]
                conditions_found = True

        # If no conditions found and we have an identifier, it's a simple selector
        if not conditions_found and selector.name:
            # This is a simple selector like "Landuse"
            pass
        self.current_selectors.append(selector)

    def enterPropertyAssignment(self, ctx):
        """Handle entering a property assignment."""
        if self._in_variable_control:
            return  # read as a whole by enterVariableControl
        if ctx.lhValue() and ctx.expression():
            prop_name = ctx.lhValue().getText()
            expr_ctx = ctx.expression()
            prop_value = _source_text(expr_ctx)

            # Detect nested object patterns: plain {…}, ClassName{…}, ClassName(…),
            # and arrays […] (of graphics, in `marker.elements: [ Dot {…} ]`).
            # This prevents inner properties (e.g. image: inside Image{…}) from
            # being collected as separate top-level assignments.
            stripped = prop_value.strip()
            is_object = (
                (stripped.startswith("{") and stripped.endswith("}"))
                or (stripped.startswith("[") and stripped.endswith("]"))
                or bool(re.match(r"[A-Za-z_]\w*\s*[{(]", stripped))
            )
            self._in_object_assignment_stack.append(is_object)

            # Only collect assignment if not inside an object property
            if not any(self._in_object_assignment_stack[:-1]):
                assignment = AstPropertyAssignment(
                    property_name=prop_name, value=prop_value
                )
                # Attach the ANTLR expression context for structured extraction
                # (used by marker/label handlers instead of regex).
                assignment._antlr_expr_ctx = ctx.expression()
                assignment._comment = _leading_comment(ctx)
                self.current_assignments.append(assignment)

    def exitPropertyAssignment(self, ctx):
        """Record a property assignment when its subtree closes."""
        if (
            hasattr(self, "_in_object_assignment_stack")
            and self._in_object_assignment_stack
        ):
            self._in_object_assignment_stack.pop()

    def _expression_to_string(self, expr: Expression) -> str:
        """Convert expression back to string representation for compatibility."""
        if isinstance(expr, IdentifierExpression):
            return expr.name
        elif isinstance(expr, ConstantExpression):
            result = str(expr.value)
            if expr.unit:
                result += f" {expr.unit}"
            return result
        elif isinstance(expr, StringExpression):
            return f'"{expr.value}"'
        elif isinstance(expr, MemberAccessExpression):
            obj_str = self._expression_to_string(expr.object)
            return f"{obj_str}.{expr.member}"
        elif isinstance(expr, BinaryOperationExpression):
            left_str = self._expression_to_string(expr.left)
            right_str = self._expression_to_string(expr.right)
            return f"{left_str} {expr.operator.value} {right_str}"
        elif isinstance(expr, InstanceExpression):
            # Handle instance expressions like {color: red; opacity: 0.5}
            if expr.class_name:
                return f"{expr.class_name}(...)"  # Simplified
            else:
                props = []
                for prop in expr.properties:
                    prop_val = self._expression_to_string(prop.value)
                    props.append(f"{prop.property}: {prop_val}")
                return "{" + "; ".join(props) + "}"
        else:
            # Fallback
            return str(expr)

    @classmethod
    def _font_member(cls, expr_ctx, top_level: bool) -> ModelFont | None:
        """The ``font: { ... }`` of a symbolizer, or a member of a marker or label.

        *expr_ctx* is the value of the property (``top_level=True``), or the
        ``{ ... }`` block that holds a ``font`` member.
        """
        if expr_ctx is None:
            return None
        font = (
            cls._extract_anonymous_dict(expr_ctx)
            if top_level
            else cls._extract_top_level_dict_value(expr_ctx, "font")
        )
        if font is None:
            return None
        _coerce_font_dict(font)
        return ModelFont.model_validate(font)

    def _handle_property_assignment_enhanced(
        self, prop_name: str, prop_value: str, symbolizer, assignment=None
    ):
        """Enhanced property assignment handler with expression support."""
        # Retrieve the ANTLR expression context stored during enterPropertyAssignment
        expr_ctx = getattr(assignment, "_antlr_expr_ctx", None) if assignment else None

        # ``fill: null`` / ``stroke: null``: not drawn (recorded in model_fields_set)
        if prop_name in ("fill", "stroke") and _empty_form(prop_value) == "null":
            setattr(symbolizer, prop_name, None)
            return
        # ``stroke: @outline``: a variable holding the whole fill or stroke
        variable = _VARIABLE_REF_RE.fullmatch(prop_value.strip())
        if prop_name in ("fill", "stroke") and variable:
            ref = VariableRef.model_validate({"variable": variable.group(1)})
            setattr(symbolizer, prop_name, ref)
            return

        if prop_name == "font":
            font = self._font_member(expr_ctx, top_level=True)
            if font is not None:
                symbolizer.font = font
                return

        # Special handler for marker property (must be first, not nested)
        if prop_name == "marker":
            form = _empty_form(prop_value)
            if form == "null":
                symbolizer.marker = None  # recorded in model_fields_set
                return
            if form == "empty":
                marker = ModelMarker()
                marker._explicit_empty = True
                symbolizer.marker = marker
                return
            if form == "no-elements":
                symbolizer.marker = ModelMarker(elements=[])
                return
            elements = []
            if expr_ctx is not None:
                elements = self._extract_elements_from_antlr(expr_ctx)
            # Use the Pydantic Marker model (not the AST dataclass) so that
            # assignment to the Pydantic Symbolizer passes validation.
            placement = (
                self._extract_top_level_dict_value(expr_ctx, "placement")
                if expr_ctx is not None
                else None
            )
            symbolizer.marker = ModelMarker(
                font=self._font_member(expr_ctx, top_level=False),
                elements=elements if elements else None,
                placement=_marker_placement(placement),
            )
            return

        if prop_name == "label":
            form = _empty_form(prop_value)
            if form == "null":
                symbolizer.label = None  # recorded in model_fields_set
                return
            if form == "empty":
                label = ModelLabel()
                label._explicit_empty = True
                symbolizer.label = label
                return
            if form == "no-elements":
                symbolizer.label = ModelLabel(elements=[])
                return
            elements = []
            placement = None
            if expr_ctx is not None:
                elements = self._extract_elements_from_antlr(expr_ctx)
                placement = self._extract_top_level_dict_value(expr_ctx, "placement")
            if placement is not None:
                ctx_map = placement.pop("_expr_ctx", {})
                for numeric_key in ("minSpacing", "maxSpacing", "priority"):
                    if numeric_key in placement:
                        value = convert_numeric_expression_value(
                            placement[numeric_key], ctx_map.get(numeric_key)
                        )
                        if isinstance(value, str) and _IDENTIFIER_RE.match(value):
                            value = {"property": value}  # a bare name is a property
                        placement[numeric_key] = value
                for flag_key in ("curvesWithLine", "alternate"):
                    if flag_key in placement:
                        placement[flag_key] = _boolean_value(placement[flag_key])
            for el in elements:  # Transform2D forbids the private _expr_ctx
                if isinstance(el, dict):
                    _coerce_transform(el)
            # Use the Pydantic Label model so it passes Symbolizer validation.
            symbolizer.label = ModelLabel(
                font=self._font_member(expr_ctx, top_level=False),
                elements=elements if elements else None,
                placement=placement,
            )
            return

        # Handle marker.elements[N]: ... assignments
        import re

        m = re.match(r"marker\.elements\[(\d+)\](?:\.(.+))?$", prop_name)
        if m:
            idx = int(m.group(1))
            member = m.group(2)
            if (
                not hasattr(self, "_pending_marker_element_assignments")
                or self._pending_marker_element_assignments is None
            ):
                self._pending_marker_element_assignments = {}
            pending = self._pending_marker_element_assignments
            if member is not None:
                # marker.elements[N].tint: purple — alter one member only
                if expr_ctx is None:
                    logger.warning("%s: cannot read the value, ignored", prop_name)
                    return
                el = pending.setdefault(idx, {"alter": True})
                *parents, leaf = member.split(".")
                for name in parents:
                    el = el.setdefault(name, {"alter": True})
                el[leaf] = self._expression_source_text(expr_ctx)
                el.setdefault("_expr_ctx", {})[leaf] = expr_ctx
                return
            props = None
            if expr_ctx is not None:
                extracted = self._extract_elements_from_antlr(expr_ctx)
                if extracted:
                    props = extracted[0]  # Single element from marker.elements[N]
            if props:
                pending[idx] = props
            else:
                logger.warning("%s: not a graphic, ignored", prop_name)
            return
        # A vendor extension property: `vendor.<vendorName>.<propertyName>: value`
        if prop_name.startswith("vendor.") and prop_name.count(".") >= 2:
            setattr(symbolizer, prop_name, _vendor_value(prop_value, expr_ctx))
            return
        # marker.elements: [ ... ] / label.elements: [ ... ] — set only the
        # elements of the marker or label (alter: true)
        if prop_name in ("marker.elements", "label.elements"):
            graphics = self._graphics_from_array(expr_ctx)
            if graphics is None:
                logger.warning("%s: not an array of graphics, ignored", prop_name)
                return
            for el in graphics:  # Transform2D forbids the private _expr_ctx
                _coerce_transform(el)
            model = ModelMarker if prop_name == "marker.elements" else ModelLabel
            setattr(
                symbolizer,
                prop_name.split(".")[0],
                model(alter=True, elements=graphics),
            )
            return
        # Handle dot notation properties like fill.color, stroke.width
        if "." in prop_name:
            parts = prop_name.split(".")
            if len(parts) != 2 or parts[0].lower() not in (
                "fill",
                "stroke",
                "colorchannels",
            ):
                logger.warning("unknown symbolizer property %r, ignored", prop_name)
            if len(parts) == 2:
                obj_name, attr_name = parts
                if obj_name.lower() == "fill":
                    if not symbolizer.fill:
                        symbolizer.fill = ModelFill()
                    symbolizer.fill.alter = True
                    if attr_name.lower() == "color":
                        symbolizer.fill.color = prop_value
                    elif attr_name.lower() == "opacity":
                        symbolizer.fill.opacity = _opacity_value(prop_value)
                elif (
                    obj_name.lower() == "colorchannels"
                    and attr_name.lower() in _COLOR_CHANNEL_KEYS
                ):
                    # Per-channel form (colorChannels.r: B04 / 2500) — collected
                    # as the Color object form; each value is converted to an
                    # expression in ast_converter.
                    if not isinstance(symbolizer.color_channels, dict):
                        symbolizer.color_channels = {"alter": True}
                    symbolizer.color_channels[attr_name.lower()] = prop_value.strip()
                elif obj_name.lower() == "stroke":
                    if not symbolizer.stroke:
                        symbolizer.stroke = ModelStroke()
                    symbolizer.stroke.alter = True
                    if attr_name.lower() == "color":
                        symbolizer.stroke.color = prop_value
                    elif attr_name.lower() == "width":
                        # Same unit-string parsing as the full-block form
                        # (_convert_stroke) — a bare assignment here would
                        # let a non-px value like "8.0 m" validate as the
                        # Stroke.width union's plain-``str`` member instead
                        # of a proper UnitValue, silently wrong downstream.
                        # Also recognizes a numeric expression over a system
                        # identifier (e.g. "viz.sd / 1000") when the ANTLR
                        # tree is available, instead of round-tripping it as
                        # opaque text (OGC issue #115).
                        symbolizer.stroke.width = convert_numeric_expression_value(
                            prop_value, expr_ctx
                        )
                    elif attr_name.lower() == "opacity":
                        symbolizer.stroke.opacity = _opacity_value(prop_value)
                    elif attr_name in _STROKE_TEXT_PROPERTIES:
                        setattr(
                            symbolizer.stroke,
                            _STROKE_TEXT_PROPERTIES[attr_name],
                            prop_value,
                        )
                    elif attr_name == "dashPattern":
                        symbolizer.stroke.dash_pattern = _dash_pattern(prop_value)
                    elif attr_name == "dashOffset":
                        symbolizer.stroke.dash_offset = _coerce_unit_scalar(
                            prop_value, expr_ctx
                        )
                    elif attr_name in _STROKE_STYLING_PROPERTIES:
                        inner = self._extract_anonymous_dict(expr_ctx)
                        if inner is not None:
                            setattr(
                                symbolizer.stroke,
                                _STROKE_STYLING_PROPERTIES[attr_name],
                                _stroke_styling(inner),
                            )
        else:
            # Handle direct properties
            prop_name_lower = prop_name.lower()
            # Handle special property value parsing for complex objects
            if prop_value.startswith("{") and prop_value.endswith("}"):
                # This is an object literal like {color: gray; opacity: 0.5}
                self._handle_object_property(
                    prop_name_lower, prop_value, symbolizer, expr_ctx
                )
            else:
                # Simple property
                if prop_name_lower == "visibility":
                    if prop_value.lower() == "false":
                        symbolizer.visibility = False
                    elif prop_value.lower() == "true":
                        symbolizer.visibility = True
                elif prop_name_lower == "opacity":
                    symbolizer.opacity = _opacity_value(prop_value)
                elif prop_name_lower in ("zorder", "z_order"):
                    symbolizer.z_order = _z_order_value(prop_value)
                elif prop_name_lower in ("singlechannel", "single_channel"):
                    symbolizer.single_channel = prop_value.strip()
                elif prop_name_lower in ("colorchannels", "color_channels"):
                    symbolizer.color_channels = prop_value.strip()
                elif prop_name_lower in ("alphachannel", "alpha_channel"):
                    symbolizer.alpha_channel = prop_value.strip()
                elif prop_name_lower in ("colormap", "color_map"):
                    symbolizer.color_map = self._parse_color_map(prop_value.strip())
                elif prop_name_lower in ("opacitymap", "opacity_map"):
                    symbolizer.opacity_map = self._parse_opacity_map(prop_value.strip())
                else:
                    logger.warning("unknown symbolizer property %r, ignored", prop_name)
        # Remove outer braces only (not all braces at start/end)
        content = prop_value
        if content.startswith("{") and content.endswith("}"):
            content = content[1:-1].strip()
        else:
            content = content.strip()
        properties: dict = {}
        if content:
            # Split by semicolon, but be careful with nested structures
            parts = []
            current_part = ""
            brace_count = 0
            bracket_count = 0

            for char in content:
                if char == "{":
                    brace_count += 1
                elif char == "}":
                    brace_count -= 1
                elif char == "[":
                    bracket_count += 1
                elif char == "]":
                    bracket_count -= 1
                elif char in (";", ",") and brace_count == 0 and bracket_count == 0:
                    if current_part.strip():
                        parts.append(current_part.strip())
                    current_part = ""
                    continue
                current_part += char

            # Add the last part
            if current_part.strip():
                parts.append(current_part.strip())

            # Parse each part as key: value, filtering out comments
            for part in parts:
                # Split multi-line parts (e.g., comment + actual property on next line)
                lines = part.split("\n")
                for line in lines:
                    line = line.strip()

                    # Skip comment-only lines
                    if line.startswith("//"):
                        continue

                    # Remove inline comments from lines
                    if "//" in line:
                        line = line.split("//")[0].strip()

                    # Skip empty lines after comment removal
                    if not line:
                        continue

                    if ":" in line:
                        key, value = line.split(":", 1)
                        key_stripped = key.strip()
                        if key_stripped:  # Make sure key is not empty
                            properties[key_stripped] = value.strip()

        # Apply properties to symbolizer
        # Coverage/Raster object properties
        if prop_name in ["hillshading", "hill_shading"]:
            # Handle hillShading: {factor: 56; sun: {azimuth: 45.0; elevation: 60.0}}
            symbolizer.hill_shading = self._parse_hill_shading_object(properties)

    def _parse_color_map(self, prop_value: str):
        """Parse a ``colorMap``: ``[v r g b, v #hex, {v, color, 'name'}, ...]``."""
        return _parse_value_map(prop_value, "colorMap", _map_color)

    def _parse_opacity_map(self, prop_value: str):
        """Parse an ``opacityMap``: ``[v opacity, {v, opacity, 'name'}, ...]``."""
        return _parse_value_map(prop_value, "opacityMap", float)

    def _parse_hill_shading_object(self, properties: dict):
        """Parse hill shading object from properties."""
        result: dict = {}
        for key, value in properties.items():
            if key == "sun":
                # Handle nested sun object: {azimuth: 45.0; elevation: 60.0}
                if (
                    isinstance(value, str)
                    and value.startswith("{")
                    and value.endswith("}")
                ):
                    sun_content = value.strip("{}").strip()
                    sun_props: dict = {}
                    if sun_content:
                        for part in sun_content.split(";"):
                            if ":" in part:
                                k, v = part.split(":", 1)
                                try:
                                    sun_props[k.strip()] = float(v.strip())
                                except ValueError:
                                    sun_props[k.strip()] = v.strip()
                    result["sun"] = sun_props
                else:
                    result["sun"] = value
            elif key in ["colorMap", "color_map"]:
                # Handle colorMap inside hillShading
                result["colorMap"] = (
                    self._parse_color_map(value) if isinstance(value, str) else value
                )
            elif key in ["opacityMap", "opacity_map"]:
                # Handle opacityMap inside hillShading
                result["opacityMap"] = (
                    self._parse_opacity_map(value) if isinstance(value, str) else value
                )
            else:
                # Handle other properties like factor
                if isinstance(value, str):
                    try:
                        result[key] = float(value) if "." in value else int(value)
                    except ValueError:
                        result[key] = value
                else:
                    result[key] = value
        return result
