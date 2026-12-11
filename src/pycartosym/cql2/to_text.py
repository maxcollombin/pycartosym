"""Serialise CQL2-JSON selector dicts back to CartoSym-CSS filter text.

This is the ``{"op": …, "args": …}`` → ``a = 'b' and c > 1`` half of the
CQL2 codec, lifted verbatim out of
:class:`pycartosym.converter.Converter` (the functions here never
touched ``self`` — they only called one another). Import the stable entry
points from :mod:`pycartosym.cql2` rather than from here directly.
"""

from __future__ import annotations

import re

__all__ = ["expression_to_text", "geojson_to_wkt"]

# A property written bare: a plain identifier, other than the words that
# CQL2-Text reads as something else (`null` is the literal, `"null"` a property).
# A dot makes it a member access, so a name with a dot is double-quoted.
_BARE_PROPERTY = re.compile(r"[^\W\d]\w*")
_RESERVED_WORDS = {
    "null", "true", "false", "and", "or", "not", "like", "in", "is", "between",
}  # fmt: skip


def _property_text(name: object) -> str:
    """A property name as CQL2-Text: double-quoted when it would not read back."""
    text = str(name)
    if _BARE_PROPERTY.fullmatch(text) and text.lower() not in _RESERVED_WORDS:
        return text
    return '"' + text.replace('"', '""') + '"'


_UNITS = {"px", "mm", "cm", "in", "pt", "em", "pc", "m", "ft"}
_ARITHMETIC_OPS = {"+", "-", "*", "/", "%", "^"}
# Binding strength of the infix operators, to know where parentheses are needed.
_PRECEDENCE = {
    "or": 1,
    "and": 2,
    "=": 3,
    "<>": 3,
    "!=": 3,
    "<": 3,
    ">": 3,
    "<=": 3,
    ">=": 3,
    "+": 4,
    "-": 4,
    "*": 5,
    "/": 5,
    "%": 5,
    "^": 6,
}


def _push_unit(unit: str, inner):
    """Move ``{unit: expr}`` back onto the numeric literals of ``expr``.

    The inverse of the unit hoisting done when reading CartoSym-CSS:
    ``{"px": {"op": "*", "args": [w, 2]}}`` is written ``w * 2 px``.

    Raises:
        ValueError: If the expression has no numeric literal to carry the unit.
    """
    if isinstance(inner, (int, float)) and not isinstance(inner, bool):
        return {unit: inner}
    if isinstance(inner, dict) and inner.get("op") in _ARITHMETIC_OPS:
        args = [_push_unit(unit, a) if _carries_unit(a) else a for a in inner["args"]]
        if any(a is not b for a, b in zip(args, inner["args"], strict=True)):
            return {**inner, "args": args}
    raise ValueError(f"cannot write unit {unit!r} on expression {inner!r}")


def _carries_unit(arg) -> bool:
    """Whether *arg* is a number or an arithmetic operation that may take a unit."""
    if isinstance(arg, (int, float)) and not isinstance(arg, bool):
        return True
    return isinstance(arg, dict) and arg.get("op") in _ARITHMETIC_OPS


def _is_negative(arg) -> bool:
    """Whether *arg* is a negative number or a one-argument ``-``."""
    if isinstance(arg, (int, float)) and not isinstance(arg, bool):
        return arg < 0
    return (
        isinstance(arg, dict)
        and arg.get("op") == "-"
        and isinstance(arg.get("args"), list)
        and len(arg["args"]) == 1
    )


def _infix_operand(arg, parent_op: str, right: bool = False) -> str:
    """Format an operand of an infix operator, parenthesised if it binds looser.

    A right operand of the same precedence is parenthesised too, since the
    operators associate to the left: ``a - (b - c)`` is not ``a - b - c``.
    """
    text = expression_to_text(arg)
    # A sign binds looser than `^` (`-a ^ 2` is `-(a ^ 2)`), so a negative base
    # of `^` needs parentheses; elsewhere a sign needs none.
    if _is_negative(arg):
        return f"({text})" if parent_op == "^" and not right else text
    if isinstance(arg, dict):
        inner = _PRECEDENCE.get(arg.get("op", ""))
        parent = _PRECEDENCE.get(parent_op, 0)
        if inner is not None and (
            inner < parent or (right and inner == parent and parent_op != "^")
        ):
            return f"({text})"
        if arg.get("op") == "?:":
            return f"({text})"
    return text


def quote_string(value: object) -> str:
    """Single-quote a string, doubling an embedded quote (CQL2 and CartoSym-CSS)."""
    return "'" + str(value).replace("'", "''") + "'"


def expression_to_text(expr, quote_bare_strings: bool = True) -> str:
    """Recursively format a selector expression dict as a CSCSS filter string.

    quote_bare_strings: when True (default) plain string values are
    single-quoted.  Set to False when the right-hand side of a sysId
    comparison is an unquoted identifier/enum (e.g. ``dataLayer.type = vector``).
    """
    if isinstance(expr, list):  # an array literal, e.g. an argument of a_equals
        items = ", ".join(expression_to_text(item, quote_bare_strings) for item in expr)
        return f"[{items}]"
    if isinstance(expr, bool):  # CQL2 literals are lower case
        return "true" if expr else "false"
    if expr is None:
        return "null"
    if not isinstance(expr, dict):
        s = str(expr)
        if not quote_bare_strings or not isinstance(expr, str):
            return s  # unquoted identifier/constant, or a number
        # A string is a CHARACTER_LITERAL, even one that reads like a number,
        # a boolean or null ('1000', 'true'): quoted, it reads back as a string.
        return quote_string(s)
    # Unit around an expression: {"px": 6} -> `6 px`, {"px": w * 2} -> `w * 2 px`
    if len(expr) == 1:
        ((unit, inner),) = expr.items()
        if unit in _UNITS:
            from ..models.types import cscss_unit

            pushed = _push_unit(unit, inner)
            if isinstance(pushed, dict) and len(pushed) == 1:
                return f"{pushed[unit]} {cscss_unit(unit)}"
            return expression_to_text(pushed)
    # Reference to a style variable: {"$ref": "#/$variables/w"} -> `@w`. A
    # pointer into an included file ("base.cs.json#/$variables/w") is written
    # the same way: the file is the one the style includes.
    if len(expr) == 1 and "#/$variables/" in str(expr.get("$ref", "")):
        return "@" + str(expr["$ref"]).partition("#/$variables/")[2]
    # Conditional: {"op": "?:", "args": [c, a, b]} -> `c ? a : b`
    if expr.get("op") == "?:" and len(expr.get("args", [])) == 3:
        cond, yes, no = (_infix_operand(a, "?:") for a in expr["args"])
        return f"{cond} ? {yes} : {no}"
    # Handle bare property reference (e.g., {"property": "viz.date"})
    if "property" in expr and len(expr) == 1:
        return _property_text(expr["property"])
    # Handle date literal (e.g., {"date": "2020-01-01"} → DATE('2020-01-01'))
    if "date" in expr and len(expr) == 1:
        return f"DATE('{expr['date']}')"
    # Handle timestamp literal
    if "timestamp" in expr and len(expr) == 1:
        return f"TIMESTAMP('{expr['timestamp']}')"
    # Handle interval literal
    if "interval" in expr and len(expr) == 1:
        parts = expr["interval"]
        args = ", ".join(
            quote_string(p) if isinstance(p, str) else expression_to_text(p)
            for p in parts
        )
        return f"INTERVAL({args})"
    # Handle BBOX literal
    if "bbox" in expr and len(expr) == 1:
        vals = ", ".join(str(v) for v in expr["bbox"])
        return f"BBOX({vals})"
    # Handle GeoJSON geometry literal (has "type" + "coordinates" or "geometries")
    if "type" in expr and ("coordinates" in expr or "geometries" in expr):
        return geojson_to_wkt(expr)
    # Function call formatting (legacy "function" key, or "op" key for a
    # non-operator function)
    if "function" in expr and "args" in expr:
        func_name = expr["function"]
        args = expr["args"]

        def format_arg(a):
            if isinstance(a, str):
                if (a.startswith("'") and a.endswith("'")) or (
                    a.startswith('"') and a.endswith('"')
                ):
                    return a
                try:
                    float(a)
                    return a
                except Exception:
                    return quote_string(a)
            return expression_to_text(a)

        args_str = ", ".join(format_arg(a) for a in args)
        return f"{func_name}({args_str})"
    op = expr.get("op")
    # Member access and indexing: `a.b`, `a[0]`
    if op in (".", "[]") and len(expr.get("args", [])) == 2:
        base, key = expr["args"]
        base_text = expression_to_text(base)
        if isinstance(base, dict) and (
            base.get("op") not in (".", "[]") and "op" in base
        ):
            base_text = f"({base_text})"
        if op == "." and isinstance(key, str):
            return f"{base_text}.{key}"
        if op == "[]" and isinstance(key, int) and not isinstance(key, bool):
            return f"{base_text}[{key}]"
    if op == "!=":  # legacy CS-JSON spelling; CartoSym-CSS only has `<>`
        op = "<>"
    args = expr.get("args", [])
    if op and isinstance(args, list):
        # Standard infix operators
        _INFIX_OPERATORS = {
            "and",
            "or",
            "=",
            "<>",
            "!=",
            "<",
            ">",
            "<=",
            ">=",
            "+",
            "-",
            "*",
            "/",
            "%",
            "^",
        }

        # --- CQL2 predicate function-call ops (S_INTERSECTS, T_BEFORE, etc.) ---
        op_lower = op.lower() if isinstance(op, str) else ""
        if (
            op_lower.startswith("s_")
            or op_lower.startswith("t_")
            or op_lower.startswith("a_")
        ):
            # Spatial/temporal/array predicates → FUNC(args)
            cql2_name = op.upper()

            def fmt_cql2_arg(a):
                return expression_to_text(a)

            if op_lower == "s_relate":
                # S_RELATE has a pattern as extra field
                pattern = expr.get("pattern", "")
                geom_args = ", ".join(fmt_cql2_arg(a) for a in args)
                return f"{cql2_name}({geom_args}, '{pattern}')"
            args_str = ", ".join(fmt_cql2_arg(a) for a in args)
            return f"{cql2_name}({args_str})"

        # --- Text operation predicates: contains, startsWith, endsWith ---
        if op_lower in ("contains", "startswith", "endswith"):
            # Written as in the Text Relation requirements (`contains(a, b)`).
            _text_op_to_cql = {
                "contains": "contains",
                "startswith": "startsWith",
                "endswith": "endsWith",
            }
            cql_name = _text_op_to_cql[op_lower]
            args_str = ", ".join(expression_to_text(a) for a in args)
            return f"{cql_name}({args_str})"

        # --- Character expression functions: casei, accenti, lowerCase, upperCase,
        #     concatenate, substitute, format ---
        _char_func_ops = {
            "casei",
            "accenti",
            "lowercase",
            "uppercase",
            "concatenate",
            "substitute",
            "format",
        }
        if op_lower in _char_func_ops:
            cql_name = op.upper()
            args_str = ", ".join(expression_to_text(a) for a in args)
            return f"{cql_name}({args_str})"

        # --- BETWEEN: {"op": "between", "args": [val, lo, hi]} ---
        if op_lower == "between" and len(args) == 3:
            val = expression_to_text(args[0])
            lo = expression_to_text(args[1])
            hi = expression_to_text(args[2])
            return f"{val} between {lo} and {hi}"

        # --- IN: {"op": "in", "args": [val, [item1, item2, ...]]} ---
        if op_lower == "in" and len(args) >= 2:
            val = expression_to_text(args[0])
            if isinstance(args[1], list):
                items = ", ".join(expression_to_text(i) for i in args[1])
            else:
                items = ", ".join(expression_to_text(a) for a in args[1:])
            return f"{val} in ({items})"

        # --- LIKE / ILIKE: {"op": "like", "args": [val, pattern]} ---
        if op_lower in ("like", "ilike") and len(args) >= 2:
            val = expression_to_text(args[0])
            pat = expression_to_text(args[1])
            return f"{val} {op_lower} {pat}"

        # --- IS NULL: {"op": "isNull", "args": [val]} ---
        if op_lower == "isnull" and len(args) == 1:
            val = expression_to_text(args[0])
            return f"{val} is null"

        # --- NOT: {"op": "not", "args": [inner]} ---
        if op_lower == "not" and len(args) == 1:
            inner = args[0]
            # Detect NOT BETWEEN, NOT IN, NOT LIKE, IS NOT NULL
            if isinstance(inner, dict):
                inner_op = (inner.get("op") or "").lower()
                inner_args = inner.get("args", [])
                if inner_op == "between" and len(inner_args) == 3:
                    val = expression_to_text(inner_args[0])
                    lo = expression_to_text(inner_args[1])
                    hi = expression_to_text(inner_args[2])
                    return f"{val} not between {lo} and {hi}"
                if inner_op == "in" and len(inner_args) >= 2:
                    val = expression_to_text(inner_args[0])
                    if isinstance(inner_args[1], list):
                        items = ", ".join(expression_to_text(i) for i in inner_args[1])
                    else:
                        items = ", ".join(expression_to_text(a) for a in inner_args[1:])
                    return f"{val} not in ({items})"
                if inner_op in ("like", "ilike") and len(inner_args) >= 2:
                    val = expression_to_text(inner_args[0])
                    pat = expression_to_text(inner_args[1])
                    return f"{val} not {inner_op} {pat}"
                if inner_op == "isnull" and len(inner_args) == 1:
                    val = expression_to_text(inner_args[0])
                    return f"{val} is not null"
            text = expression_to_text(inner)
            # NOT binds tighter than AND / OR: `not (a or b)` needs its brackets
            if isinstance(inner, dict) and inner.get("op") in ("and", "or", "?:"):
                return f"not ({text})"
            return f"not {text}"

        # Format n-ary ops (like 'and', 'or')
        if op in ("and", "or"):

            def needs_parens(arg, index):
                # `and` / `or` read to the left, so a nested one of the same
                # operator only needs brackets as a later operand:
                # `x and (y and z)` is not `x and y and z`.
                if not (isinstance(arg, dict) and arg.get("op") in ("and", "or")):
                    return False
                return arg.get("op") != op or index > 0

            joined = f" {op} ".join(
                (
                    f"({expression_to_text(a)})"
                    if needs_parens(a, i)
                    else expression_to_text(a)
                )
                for i, a in enumerate(args)
            )
            return joined
        # Non-operator "op" values are function calls
        # (e.g. {"op": "Text", "args": [...]})
        if op not in _INFIX_OPERATORS:

            def format_func_arg(a):
                if isinstance(a, str):
                    if (a.startswith("'") and a.endswith("'")) or (
                        a.startswith('"') and a.endswith('"')
                    ):
                        return a
                    try:
                        float(a)
                        return a
                    except Exception:
                        return quote_string(a)
                return expression_to_text(a)

            args_str = ", ".join(format_func_arg(a) for a in args)
            return f"{op}({args_str})"
        # A negation: {"op": "-", "args": [x]} -> `-x`; the operand is
        # parenthesised unless it is a power or a simple operand.
        if op == "-" and len(args) == 1:
            operand = expression_to_text(args[0])
            loose = isinstance(args[0], dict) and (
                _PRECEDENCE.get(args[0].get("op", ""), 6) < 6
            )
            return f"-({operand})" if loose or _is_negative(args[0]) else f"-{operand}"
        # Format binary comparison ops
        if len(args) == 2:
            left_arg, right_arg = args[0], args[1]
            left = _infix_operand(left_arg, op)
            # If left side is a sysId, right side is an identifier/enum — don't quote
            right_quote = not (isinstance(left_arg, dict) and "sysId" in left_arg)
            if isinstance(right_arg, dict) and right_quote:
                right = _infix_operand(right_arg, op, right=True)
            elif isinstance(right_arg, dict) and set(right_arg) == {"property"}:
                # Against a sysId a bare word is an enumeration value, so a
                # property must be double-quoted to stay one on the way back.
                right = f'"{right_arg["property"]}"'
            else:
                right = expression_to_text(right_arg, quote_bare_strings=right_quote)
            return f"{left} {op} {right}"
    # Handle sysId
    if "sysId" in expr:
        return str(expr["sysId"])
    if "property" in expr:
        return _property_text(expr["property"])
    return str(expr)


def geojson_to_wkt(geojson: dict) -> str:
    """Convert a GeoJSON geometry dict to WKT text."""
    gtype = geojson.get("type", "")
    coords = geojson.get("coordinates")

    if gtype == "Point" and coords:
        return f"POINT({' '.join(str(c) for c in coords)})"
    if gtype == "LineString" and coords:
        pts = ", ".join(" ".join(str(c) for c in pt) for pt in coords)
        return f"LINESTRING({pts})"
    if gtype == "Polygon" and coords:
        rings = ", ".join(
            "(" + ", ".join(" ".join(str(c) for c in pt) for pt in ring) + ")"
            for ring in coords
        )
        return f"POLYGON({rings})"
    if gtype == "MultiPoint" and coords:
        pts = ", ".join("(" + " ".join(str(c) for c in pt) + ")" for pt in coords)
        return f"MULTIPOINT({pts})"
    if gtype == "MultiLineString" and coords:
        lines = ", ".join(
            "(" + ", ".join(" ".join(str(c) for c in pt) for pt in line) + ")"
            for line in coords
        )
        return f"MULTILINESTRING({lines})"
    if gtype == "MultiPolygon" and coords:
        polys = ", ".join(
            "("
            + ", ".join(
                "(" + ", ".join(" ".join(str(c) for c in pt) for pt in ring) + ")"
                for ring in poly
            )
            + ")"
            for poly in coords
        )
        return f"MULTIPOLYGON({polys})"
    if gtype == "GeometryCollection":
        geoms = geojson.get("geometries", [])
        parts = ", ".join(geojson_to_wkt(g) for g in geoms)
        return f"GEOMETRYCOLLECTION({parts})"
    return str(geojson)
