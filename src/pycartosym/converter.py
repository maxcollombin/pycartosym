"""Converter module for transforming between different formats.

This module provides conversion capabilities between CartoSym CSS and other formats,
using Pydantic models for robust validation and serialization.
"""

from __future__ import annotations

import logging
import math
import os
from pathlib import Path
from typing import Any

from pydantic import BaseModel, ValidationError

from .cql2.to_json import split_on_comparison_operator
from .cql2.to_text import quote_string
from .models import Style
from .models.styles import VariableControl
from .models.symbolizers import Fill, Stroke, indexed_element_updates
from .models.types import UnitType, WebColorName, cscss_unit, json_unit
from .models.value_expressions import VariableRef
from .parser import CartoSymParser

logger = logging.getLogger(__name__)

# Members that make a dict an expression rather than an instance
_EXPRESSION_KEYS = frozenset({"op", "property", "sysId", "variable"})

_UNIT_KEYS = {u.value for u in UnitType}


_UNIT_ABBREVIATIONS = {unit.value for unit in UnitType}


class Converter:
    """Main converter class for format transformations using Pydantic models."""

    def __init__(self, inline_includes: bool = False) -> None:
        """Create the converter with a fresh :class:`CartoSymParser`.

        Args:
            inline_includes: Merge ``.include``d files into the result instead
                of writing their paths as ``$include``.
        """
        self.parser = CartoSymParser(inline_includes=inline_includes)

    def _resolve_path(self, path: str | Path) -> Path:
        """Resolve *path* relative to the project root (the ``pyproject.toml`` dir).

        Absolute or already-existing paths are returned unchanged.
        """
        p = Path(path)
        if p.is_absolute() or p.exists():
            return p
        # Cherche la racine du projet
        root = Path(__file__).resolve().parent.parent.parent
        pyproject = root / "pyproject.toml"
        if pyproject.exists():
            abs_path = root / p
            return abs_path
        return p

    def cscss_to_csjson(self, cscss_input: str | Path | Style) -> dict[str, Any]:
        """Convert CartoSym CSS (CSCSS) to CartoSym JSON (CSJSON) format.

        Args:
            cscss_input: CSCSS string, file path, or Style model

        Returns:
            Dictionary representation suitable for CSJSON serialization
        """
        if isinstance(cscss_input, Style):
            # Already a Style model
            style = cscss_input
        elif isinstance(cscss_input, (str, Path)):
            # Check if it's a path first (shorter strings, no newlines)
            if isinstance(cscss_input, Path):
                resolved = self._resolve_path(cscss_input)
                style = self.parser.parse_file_to_pydantic(resolved)
            elif (
                isinstance(cscss_input, str)
                and cscss_input.strip()
                and len(cscss_input) < 500
                and "\n" not in cscss_input
                and os.path.isfile(cscss_input)  # False, not OSError, for a long name
            ):
                resolved = self._resolve_path(cscss_input)
                style = self.parser.parse_file_to_pydantic(resolved)
            else:
                # Parse from string using ANTLR parser
                style = self.parser.parse_string_to_pydantic(cscss_input)
        else:
            raise ValueError("Invalid input type - expected str, Path, or Style model")

        result = style.to_dict()
        # Post-process the CS-JSON dict in one recursive pass: fix an
        # invalid/sysId-expression selector shape and unit-value
        # serialization (previously three separate full-tree traversals —
        # _fix_invalid_selectors, _fix_unit_values, _fix_sysid_expressions —
        # each walking the same structure on its own).
        self._postprocess_csjson(result)
        return result

    def _postprocess_csjson(self, data):
        """Recursively apply every CS-JSON node-level fix in a single pass."""
        if isinstance(data, dict):
            self._fix_selector(data)
            self._fix_unit_values(data)
            for value in data.values():
                if isinstance(value, (dict, list)):
                    self._postprocess_csjson(value)
        elif isinstance(data, list):
            for item in data:
                self._postprocess_csjson(item)

    def _fix_selector(self, data):
        """Fix this node's own ``selector`` key in place, if present.

        A ``sysId`` value containing a comparison operator (e.g.
        ``"viz.sd > 100"``) is split into a proper ``op``/``args`` selector.
        A bare ``{"property": X}`` selector is kept: it is a boolean
        property (``[visible]``), which the schema accepts as a selector.
        """
        selector = data.get("selector")
        if not isinstance(selector, dict):
            return
        sysid = selector.get("sysId")
        if not isinstance(sysid, str):
            return
        split = split_on_comparison_operator(sysid, quoted_guard=False)
        if split is None:
            return
        op, left_part, right_part = split
        try:
            right_value = float(right_part) if "." in right_part else int(right_part)
        except ValueError:
            right_value = right_part.strip("'\"")
        data["selector"] = {"op": op, "args": [{"sysId": left_part}, right_value]}

    def csjson_to_style(self, csjson_input: str | dict[str, Any] | Path) -> Style:
        """Convert CSJSON to CartoSym Style model.

        Args:
            csjson_input: CSJSON string, dictionary, or file path

        Returns:
            Validated Style model
        """
        if isinstance(csjson_input, Style):
            return csjson_input
        elif isinstance(csjson_input, Path) or (
            isinstance(csjson_input, str) and os.path.isfile(csjson_input)
        ):
            file_path = self._resolve_path(csjson_input)
            with open(file_path, encoding="utf-8") as f:
                content = f.read()
            return Style.from_json(content)
        elif isinstance(csjson_input, str):
            # Parse JSON string
            return Style.from_json(csjson_input)
        elif isinstance(csjson_input, dict):
            # Parse dictionary
            return Style.from_dict(csjson_input)
        else:
            raise ValueError(
                "Invalid input type - expected str, dict, Path, or Style model"
            )

    def csjson_to_cscss(self, csjson_input: str | dict[str, Any] | Path) -> str:
        """Convert CSJSON to CartoSym CSS (CSCSS) format.

        Args:
            csjson_input: CSJSON string, dictionary, or file path

        Returns:
            CSCSS string representation
        """
        # First convert to Style model for validation
        style = self.csjson_to_style(csjson_input)

        # Then convert Style to CSS
        return self.style_to_cscss(style)

    def style_to_cscss(self, style: Style) -> str:
        """Convert Style model to CSCSS string with pretty-print indentation."""
        lines = []
        # Add metadata + $include as CSCSS directives (same header block —
        # the grammar's own ``styleSheet: metadata* variableDef*
        # stylingRuleList?`` puts .include alongside .title/.description/etc.,
        # before any @variable declaration).
        header_lines = []
        for comment in (style.comment, style.metadata and style.metadata.comment):
            if comment:
                header_lines.extend(self._comment_lines(comment))
        if style.metadata:
            if getattr(style.metadata, "id", None):
                header_lines.append(f".id {quote_string(style.metadata.id)}")
            if getattr(style.metadata, "title", None):
                header_lines.append(f".title {quote_string(style.metadata.title)}")
            if getattr(style.metadata, "description", None):
                header_lines.append(
                    f".description {quote_string(style.metadata.description)}"
                )
            # One line per value: `.author`, `.keyword`, `.geoDataClass`.
            for directive, values in (
                ("author", style.metadata.authors),
                ("keyword", style.metadata.keywords),
                ("geoDataClass", style.metadata.geo_data_classes),
            ):
                for value in values or []:
                    header_lines.append(f".{directive} {quote_string(value)}")
        if style.include:
            includes = (
                style.include if isinstance(style.include, list) else [style.include]
            )
            for path in includes:
                header_lines.append(f".include {quote_string(path)}")
        if header_lines:
            lines.extend(header_lines)
            lines.append("")  # Empty line after metadata/include

        # @variable declarations — usage sites (``@name`` references inside
        # rules) are already resolved to their literal value by the reader
        # (see parser.py's ``enterVariableDef``), so only the declaration
        # itself round-trips; re-emitting it is still strictly better than
        # dropping it, and lets a re-parse repopulate ``style.variables``.
        if style.variables:
            for name, value in style.variables.items():
                lines.append(f"@{name} = {self._format_variable_value(value)};")
            lines.append("")  # Empty line after variable declarations
        if style.variable_controls:
            for name, control in style.variable_controls.items():
                lines.extend(self._variable_control_to_css(name, control))
            lines.append("")

        # Add only top-level rules; nested rules are emitted only within their parent
        for rule in style.styling_rules:
            lines.extend(self._rule_to_css(rule, emit_nested=True, indent=0))
            lines.append("")  # Empty line between rules

        return "\n".join(lines).strip()

    def _variable_control_to_css(
        self, name: str, control: VariableControl
    ) -> list[str]:
        """The ``@name { ... };`` block of a variable control."""
        members = []
        for key in ("title", "description", "minimum", "maximum", "step"):
            value = getattr(control, key)
            if value is not None:
                members.append(f"{key}: {self._format_variable_value(value)}")
        if control.options is not None:
            options = []
            for option in control.options:
                parts = [f"value: {self._format_variable_value(option.value)}"]
                if option.title is not None:
                    parts.append(f"title: {quote_string(option.title)}")
                options.append("{ " + "; ".join(parts) + " }")
            members.append(f"options: [ {', '.join(options)} ]")
        if control.override is not None:
            members.append(f"override: {control.override}")
        lines = self._comment_lines(control.comment) if control.comment else []
        return [*lines, f"@{name} {{ {'; '.join(members)} }};"]

    def _format_variable_value(self, value: Any) -> str:
        """Format a ``Variable.value`` for a ``@name = value;`` declaration.

        ``parser.py``'s ``enterVariableDef`` already reduces the RHS to a
        plain ``int``/``float``/``str`` (quotes stripped either way), so a
        quoted string round-trips to the same value as a bare one — quoting
        unconditionally here is the unambiguous, always-valid choice.
        """
        if isinstance(value, (int, float)) and not isinstance(value, bool):
            return str(value)
        if (
            isinstance(value, dict)
            and len(value) == 1
            and value.keys() <= set(_UNIT_KEYS)
        ):
            return self._format_selector_expr(value)  # `3 px`
        if isinstance(value, dict) and not value.keys() & _EXPRESSION_KEYS:
            return self._format_instance_variable(value)
        if isinstance(value, dict):  # an expression: `3 px`, `@a * 2`...
            return self._format_selector_expr(value)
        if isinstance(value, list):  # a colour: [r, g, b]
            return self._format_color(value)
        return quote_string(value)

    def _format_instance_variable(self, value: dict) -> str:
        """A variable holding a whole stroke or fill, as a ``{ ... }`` instance."""
        for model, to_css in ((Stroke, self._stroke_to_css), (Fill, self._fill_to_css)):
            try:
                part = model.model_validate(value)
            except ValidationError:
                continue
            lines = to_css(part)
            if len(lines) == 1:
                body = str(lines[0]).strip()
                return body[body.index(":") + 1 :].strip().removesuffix(";")
        raise NotImplementedError(
            f"A variable holding {value!r} has no CartoSym-CSS form "
            "(only a fill or a stroke is written as an instance)"
        )

    @staticmethod
    def _comment_lines(text: str) -> list[str]:
        """Render a ``$comment`` as CSCSS comment line(s).

        A single line without ``*/`` becomes ``/* … */``; anything else is
        written as one ``//`` comment per line, which cannot be cut short.
        """
        if "\n" not in text and "*/" not in text:
            return [f"/* {text} */"]
        return [f"// {line}".rstrip() for line in text.splitlines()]

    def _rule_to_css(self, rule, emit_nested=True, indent=0) -> list:
        """Convert StylingRule model to CSS lines with pretty-print indentation."""
        lines: list[str] = []
        pad = "    " * indent
        # Add rule comment if present
        if rule.comment:
            lines.extend(f"{pad}{c}" for c in self._comment_lines(rule.comment))
        # Add selector
        if rule.selector:
            selector_str = self._selector_to_cscss(rule.selector)
            lines.append(f"{pad}{selector_str}")
        # Add symbolizer
        lines.append(f"{pad}{{")
        if rule.name:
            lines.append(f"{pad}    .name {quote_string(rule.name)}")
        if rule.symbolizer:
            if getattr(rule.symbolizer, "comment", None):
                lines.extend(
                    f"{pad}    {c}"
                    for c in self._comment_lines(rule.symbolizer.comment)
                )
            for line in self._symbolizer_to_css(rule.symbolizer, indent=indent + 1):
                lines.append(f"{pad}    {line.lstrip()}")
        # Emit nested rules only within this block
        if emit_nested and getattr(rule, "nested_rules", None):
            for nested_rule in rule.nested_rules:
                lines.extend(
                    self._rule_to_css(nested_rule, emit_nested=True, indent=indent + 1)
                )
        lines.append(f"{pad}}}")
        return lines

    @staticmethod
    def _data_layer_names(expr) -> list | None:
        """Layer names of ``dataLayer.id = x`` (or an OR of them), else None."""

        def one(e):
            if (
                isinstance(e, dict)
                and e.get("op") == "="
                and isinstance(e.get("args"), list)
                and len(e["args"]) == 2
                and isinstance(e["args"][0], dict)
                and e["args"][0].get("sysId") == "dataLayer.id"
            ):
                val = e["args"][1]
                return (
                    val["property"]
                    if isinstance(val, dict) and "property" in val
                    else val
                )
            return None

        if isinstance(expr, dict) and expr.get("op") == "or":
            parts = [one(e) for e in expr.get("args") or []]
            return parts if parts and None not in parts else None
        name = one(expr)
        return None if name is None else [name]

    @staticmethod
    def _layer_name_token(name) -> str:
        """A layer name as a selector token, quoted if not a plain identifier."""
        text = str(name)
        return text if text.replace("_", "").replace(".", "").isalnum() else f'"{text}"'

    def _selector_to_cscss(self, selector) -> str:
        """Convert a selector (dict, list, or str) to a CSCSS selector string.

        Handles:
        - Landuse
        - Landuse[other filter]
        - [complex filter]
        """
        # A boolean selector: `[true]` selects everything, `[false]` nothing
        if isinstance(selector, bool):
            return "[true]" if selector else "[false]"
        # Simple string selector
        if isinstance(selector, str):
            return selector
        # List of selectors (rare, but possible)
        if isinstance(selector, list):
            if len(selector) == 1 and isinstance(selector[0], dict):
                return self._selector_to_cscss(selector[0])
            return " ".join(self._selector_to_cscss(s) for s in selector)
        # Dict selector (expression)
        if isinstance(selector, dict):
            # Special cases: bare layer name(s) — `Roads`, `Roads Railways` —
            # optionally followed by a filter: `Roads[filter]`. Several names
            # are an OR among themselves, ANDed with the rest (clause 17).
            args = selector.get("args") if selector.get("op") == "and" else None
            args = args if isinstance(args, list) else [selector]
            for i, arg in enumerate(args):
                names = self._data_layer_names(arg)
                if names:
                    id_str = " ".join(self._layer_name_token(n) for n in names)
                    other_args = args[:i] + args[i + 1 :]
                    if not other_args:
                        return id_str
                    filter_expr = (
                        other_args[0]
                        if len(other_args) == 1
                        else {"op": "and", "args": other_args}
                    )
                    return f"{id_str}[{self._format_selector_expr(filter_expr)}]"
            # Otherwise, always reconstruct as a filter expression
            return f"[{self._format_selector_expr(selector)}]"
        # Fallback
        return str(selector)

    def _expr_text(self, expr) -> str:
        """An expression as a CSS value; a property is the bare identifier."""
        if isinstance(expr, dict) and set(expr) == {"property"}:
            return str(expr["property"])
        return self._format_selector_expr(expr)

    def _format_selector_expr(self, expr, _quote_bare_strings: bool = True) -> str:
        """Format a CQL2-JSON selector dict as a CSCSS filter string.

        Thin wrapper over :func:`pycartosym.cql2.to_text.expression_to_text`;
        the logic lives in the ``cql2`` package.
        """
        from .cql2.to_text import expression_to_text

        return expression_to_text(expr, _quote_bare_strings)

    def _geojson_to_wkt(self, geojson: dict) -> str:
        """Convert a GeoJSON geometry dict to WKT text (see ``cql2.to_text``)."""
        from .cql2.to_text import geojson_to_wkt

        return geojson_to_wkt(geojson)

    def _symbolizer_to_css(self, symbolizer, indent=1) -> list:
        """Convert Symbolizer model to CSS property lines."""
        lines = []
        # Core symbolizer properties
        if getattr(symbolizer, "visibility", None) is not None:
            lines.append(f"  visibility: {str(symbolizer.visibility).lower()};")
        if getattr(symbolizer, "opacity", None) is not None:
            lines.append(f"  opacity: {self._format_value(symbolizer.opacity)};")
        # Support both z_order and zOrder
        zorder_val = getattr(symbolizer, "zOrder", None)
        if zorder_val is None:
            zorder_val = getattr(symbolizer, "z_order", None)
        if zorder_val is not None:
            lines.append(f"  zOrder: {self._format_value(zorder_val)};")
        if getattr(symbolizer, "font", None) is not None:
            lines.append("  " + self._font_to_css(symbolizer.font, "    ") + ";")
        # An explicit ``null`` is not the same as an absent property: for
        # ``fill`` / ``stroke`` it means not drawn, for ``marker`` / ``label`` it
        # unsets the default (writing nothing would leave the default in place).
        explicit: set[str] = getattr(symbolizer, "model_fields_set", set())
        # Vector symbolizers
        if isinstance(getattr(symbolizer, "fill", None), VariableRef):
            lines.append(f"  fill: @{symbolizer.fill.variable};")
        elif getattr(symbolizer, "fill", None):
            lines.extend(self._fill_to_css(symbolizer.fill))
        elif "fill" in explicit:
            lines.append("  fill: null;")
        if isinstance(getattr(symbolizer, "stroke", None), VariableRef):
            lines.append(f"  stroke: @{symbolizer.stroke.variable};")
        elif getattr(symbolizer, "stroke", None):
            lines.extend(self._stroke_to_css(symbolizer.stroke))
        elif "stroke" in explicit:
            lines.append("  stroke: null;")
        marker = getattr(symbolizer, "marker", None)
        if marker is not None and not hasattr(marker, "elements"):
            # the grammar only takes a `{ ... }` object as the value of `marker`
            raise NotImplementedError(
                "A marker given as an expression has no CartoSym-CSS form"
            )
        if marker:
            lines.extend(self._marker_to_css(marker))
        elif "marker" in explicit:
            lines.append("  marker: null;")
        if getattr(symbolizer, "label", None):
            lines.extend(self._label_to_css(symbolizer.label))
        elif "label" in explicit:
            lines.append("  label: null;")
        # Coverage / raster symbolizer properties
        # Use explicit None-check (not `or`) to correctly handle 0 / 0.0 / False
        sc = getattr(symbolizer, "single_channel", None)
        if sc is None:
            sc = getattr(symbolizer, "singleChannel", None)
        if sc is not None:
            lines.append(f"  singleChannel: {self._channel_expr_to_css(sc)};")
        cc = getattr(symbolizer, "color_channels", None)
        if cc is None:
            cc = getattr(symbolizer, "colorChannels", None)
        if isinstance(cc, dict) and any(k in cc for k in ("r", "g", "b")):
            lines.extend(
                f"  colorChannels.{k}: {self._channel_expr_to_css(cc[k])};"
                for k in ("r", "g", "b")
                if k in cc
            )
        elif cc is not None:
            lines.append(f"  colorChannels: {self._channels_to_css(cc)};")
        ac = getattr(symbolizer, "alpha_channel", None)
        if ac is None:
            ac = getattr(symbolizer, "alphaChannel", None)
        if ac is not None:
            lines.append(f"  alphaChannel: {self._channel_expr_to_css(ac)};")
        cm = getattr(symbolizer, "color_map", None)
        if cm is None:
            cm = getattr(symbolizer, "colorMap", None)
        if cm is not None:
            lines.append(f"  colorMap: {self._color_map_to_css(cm)};")
        om = getattr(symbolizer, "opacity_map", None)
        if om is None:
            om = getattr(symbolizer, "opacityMap", None)
        if om is not None:
            lines.append(f"  opacityMap: {self._opacity_map_to_css(om)};")
        hs = getattr(symbolizer, "hill_shading", None)
        if hs is None:
            hs = getattr(symbolizer, "hillShading", None)
        if hs is not None:
            lines.extend(self._hill_shading_to_css(hs, sym_indent=indent))
        vendor = getattr(symbolizer, "__pydantic_extra__", None) or {}
        for key, value in vendor.items():
            text = self._vendor_value_text(value)
            if text is None:
                logger.warning(
                    "Vendor property %s has no CartoSym-CSS form and is not written",
                    key,
                )
            else:
                lines.append(f"  {key}: {text};")
        return lines

    def _scaling_text(self, scaling) -> str | None:
        """``transform.scaling`` (a Scale2D) as ``x y``, or None if absent."""
        if scaling is None:
            return None
        if isinstance(scaling, dict) and "x" in scaling and "y" in scaling:
            x, y = scaling["x"], scaling["y"]
        elif isinstance(scaling, (list, tuple)) and len(scaling) == 2:
            x, y = scaling
        else:
            expr = self._format_numeric_expression(scaling)
            if expr is None:
                logger.warning("transform.scaling %r has no CartoSym-CSS form", scaling)
            return expr

        def simple(v) -> bool:  # a tuple `x y` takes numbers and identifiers only
            return isinstance(v, (int, float)) or (
                isinstance(v, dict) and set(v) == {"property"}
            )

        if simple(x) and simple(y):
            return f"{self._format_axis_value(x)} {self._format_axis_value(y)}"
        if isinstance(scaling, dict):
            return f"{{x: {self._format_value(x)}; y: {self._format_value(y)}}}"
        return f"({self._format_value(x)}, {self._format_value(y)})"

    def _vendor_value_text(self, value) -> str | None:
        """A vendor property's value as CSS: a literal, unit value or expression."""
        if isinstance(value, bool):
            return "true" if value else "false"
        if isinstance(value, (int, float)):
            return str(value)
        if isinstance(value, str):
            return quote_string(value)
        if (
            isinstance(value, dict)
            and len(value) == 1
            and next(iter(value)) in _UNIT_KEYS
        ):
            return self._format_unit_value(value)
        if isinstance(value, dict) and ("property" in value or "op" in value):
            return self._expr_text(value)
        return None

    def _angle_expression_text(self, unit: str, value) -> str:
        """``{"deg": expr}`` as ``expr`` (the default unit), ``rad`` converted."""
        if hasattr(value, "model_dump"):
            value = value.model_dump(by_alias=True, exclude_none=True)
        text = self._expr_text(value)
        return text if unit == "deg" else f"({text}) * {math.degrees(1)!r}"

    def _channel_expr_to_css(self, expr) -> str:
        """Format a channel expression to CSCSS.

        The expression is a property-ref, an operation or function call
        (arithmetic, ``?:``, ``pow(...)``...), or a literal; operations go
        through the same CQL2 writer as selectors and ``opacity``.
        """
        if isinstance(expr, dict):
            if "property" in expr:
                return str(expr["property"])
            if "op" in expr:
                return self._format_selector_expr(expr)
        return str(expr)

    def _channels_to_css(self, channels) -> str:
        """Format colorChannels (list of property-refs or single expr) to CSCSS."""
        if isinstance(channels, list):
            return " ".join(self._channel_expr_to_css(c) for c in channels)
        return self._channel_expr_to_css(channels)

    def _color_entry_to_css(self, entry) -> str:
        """Format one colorMap entry [threshold, color] to CSCSS."""
        if isinstance(entry, (list, tuple)) and len(entry) >= 2:
            threshold = entry[0]
            color = entry[1]
            if isinstance(color, (list, tuple)) and len(color) == 3:
                color_str = f"{int(color[0])} {int(color[1])} {int(color[2])}"
            elif isinstance(color, dict) and "r" in color:
                color_str = "{} {} {}".format(
                    int(color["r"]), int(color["g"]), int(color["b"])
                )
            else:
                color_str = self._format_color(color)
            if len(entry) == 3:  # a name for the legend: only an instance holds it
                return (
                    f"{{{threshold}, {self._format_color(color)}, "
                    f"{quote_string(entry[2])}}}"
                )
            return f"{threshold} {color_str}"
        return str(entry)

    def _color_map_to_css(self, color_map) -> str:
        """Format colorMap to CSCSS array syntax: [v1 r g b, v2 name, ...]."""
        if isinstance(color_map, list):
            entries = ", ".join(self._color_entry_to_css(e) for e in color_map)
            return f"[{entries}]"
        return str(color_map)

    def _opacity_map_to_css(self, opacity_map) -> str:
        """Format opacityMap to CSCSS array syntax: [v1 op1, v2 op2, ...]."""
        if isinstance(opacity_map, list):
            entries = []
            for e in opacity_map:
                if isinstance(e, (list, tuple)) and len(e) == 3:
                    entries.append(f"{{{e[0]}, {e[1]}, {quote_string(e[2])}}}")
                elif isinstance(e, (list, tuple)) and len(e) >= 2:
                    entries.append(f"{e[0]} {e[1]}")
                else:
                    entries.append(str(e))
            return "[" + ", ".join(entries) + "]"
        return str(opacity_map)

    def _hill_shading_to_css(self, hill_shading, sym_indent=1) -> list:
        """Format hillShading object to CSCSS property lines."""
        if not isinstance(hill_shading, dict):
            return []
        parts = []
        factor = hill_shading.get("factor")
        if factor is not None:
            parts.append(f"factor: {factor}")
        sun = hill_shading.get("sun")
        if sun and isinstance(sun, dict):
            sun_parts = "; ".join(f"{k}: {v}" for k, v in sun.items())
            parts.append(f"sun: {{{sun_parts}}}")
        cm = hill_shading.get("colorMap")
        if cm is not None:
            parts.append(f"colorMap: {self._color_map_to_css(cm)}")
        om = hill_shading.get("opacityMap")
        if om is not None:
            parts.append(f"opacityMap: {self._opacity_map_to_css(om)}")
        if not parts:
            return []
        # Multi-line block. The returned string has no leading whitespace on the
        # first line (caller does lstrip + re-indent). Continuation lines carry
        # absolute indentation: sym_indent levels for the closing }, and
        # sym_indent+1 levels for the inner properties.
        inner_pad = "    " * (sym_indent + 1)
        close_pad = "    " * sym_indent
        sep = ";\n" + inner_pad
        inner = sep.join(parts)
        return [f"hillShading: {{\n{inner_pad}{inner};\n{close_pad}}};"]

    def _marker_to_css(self, marker) -> list:
        """Convert Marker model to CSS lines.

        Two forms:
        * Normal list → ``marker: { elements: [ Type { ... }, ... ] };``
        * Indexed override → ``marker.elements[N]: Type { ... };``

        Raises:
            NotImplementedError: If ``position``/``opacity`` is set. The
                CartoSym-CSS grammar has no ``marker: { position: ...;
                opacity: ...; ... }`` syntax — only CS-JSON input can
                populate these two fields, and the AST's own ``Marker``
                dataclass doesn't even carry them, confirming there is no
                read-side counterpart to write back to.
        """
        lines: list[str] = []
        for field in ("position", "opacity"):
            if getattr(marker, field, None) is not None:
                raise NotImplementedError(
                    f"marker.{field}: not yet written back to CartoSym-CSS "
                    "(no grammar syntax for it)"
                )
        elements = getattr(marker, "elements", None)
        font = getattr(marker, "font", None)
        if font is not None and getattr(marker, "alter", None):
            raise NotImplementedError(
                "marker.font: not yet written back to CartoSym-CSS "
                "(no syntax to alter the font of a marker)"
            )
        placement = getattr(marker, "placement", None)
        if placement is not None and getattr(marker, "alter", None):
            raise NotImplementedError(
                "marker.placement: not yet written back to CartoSym-CSS "
                "(no syntax to alter the placement of a marker)"
            )
        font_text = (
            f"{self._font_to_css(font, '                ')}, "
            if font is not None
            else ""
        )
        if placement is not None:
            at = getattr(placement, "at", None)
            # `at: []` (drawn nowhere) differs from no `at` (drawn at the points).
            if at is not None:
                at_text = f"at: [ {', '.join(at)} ]"
            elif "at" in getattr(placement, "model_fields_set", set()):
                at_text = "at: null"
            else:
                at_text = ""
            placement_text = f"placement: {{{at_text}}}"
        else:
            placement_text = ""
        if not elements:
            if (font is not None or placement is not None) and elements is None:
                head = ", ".join(
                    x for x in (font_text.removesuffix(", "), placement_text) if x
                )
                return [f"  marker: {{{head}}};"]
            if getattr(marker, "alter", None):
                if elements is not None:  # alter: true, elements: [] — clear them
                    lines.append("  marker.elements: [];")
                return lines  # an alteration with no element changes nothing
            if elements is None:
                # A Marker with nothing in it is the explicit ``{ }`` (the
                # default again); an absent marker is ``None`` and never gets here.
                if not marker.model_dump(exclude_none=True):
                    lines.append("  marker: { };")
            else:
                lines.append("  marker: {elements: []};")
            return lines

        # ── Indexed override: marker.elements[N]: Type { ... } ────────────────
        updates = indexed_element_updates(elements)
        if updates is not None:
            for update in updates:
                value = update["value"]
                index = update["index"]
                if (
                    isinstance(value, dict)
                    and value.get("alter") is True
                    and not value.get("type")
                ):
                    # No type to write: change the members of the element one by
                    # one, which is how CartoSym-CSS reads an update without type.
                    for member in self._graphic_prop_lines(value, indent=2):
                        if member != "alter: true":
                            lines.append(f"  marker.elements[{index}].{member};")
                    continue
                lines.append(f"  marker.elements[{index}]:")
                block = self._graphic_element_to_css_block(value, indent=15)
                lines.append(f"     {block};")
            return lines

        # ── Normal list: marker: { elements: [ ... ] } ───────────────────────
        element_strs = []
        for el in (elements if isinstance(elements, list) else [elements]):
            element_strs.append(self._graphic_element_to_css_block(el, indent=15))
        elements_block = (
            "[\n                "
            + ",\n                ".join(element_strs)
            + "\n             ]"
        )
        if getattr(marker, "alter", None):
            # Only the elements change: the marker's other members stay as set
            lines.append(f"  marker.elements: {elements_block};")
        else:
            tail = f", {placement_text}" if placement_text else ""
            lines.append(f"  marker: {{{font_text}elements: {elements_block}{tail}}};")
        return lines

    def _label_to_css(self, label) -> list:
        """Convert Label model to CSS lines.

        Raises:
            NotImplementedError: If ``position``/``opacity`` is set —
                same reasoning as :meth:`_marker_to_css`'s own guard: no
                CartoSym-CSS grammar syntax reaches these two fields
                (confirmed empirically — parsing ``label: { position:
                ...; opacity: ...; elements: [...] }`` silently drops
                both rather than populating them).
        """
        lines: list[str] = []
        for field in ("position", "opacity"):
            if getattr(label, field, None) is not None:
                raise NotImplementedError(
                    f"label.{field}: not yet written back to CartoSym-CSS "
                    "(no grammar syntax for it)"
                )
        elements = getattr(label, "elements", None)
        placement = getattr(label, "placement", None)
        font = getattr(label, "font", None)
        if font is not None and getattr(label, "alter", None):
            raise NotImplementedError(
                "label.font: not yet written back to CartoSym-CSS "
                "(no syntax to alter the font of a label)"
            )
        parts = []
        if font is not None:
            parts.append(self._font_to_css(font, "                "))
        if elements is not None and not elements:
            parts.append("elements: []")
        if elements:
            element_strs = [
                self._graphic_element_to_css_block(el, indent=15)
                for el in (elements if isinstance(elements, list) else [elements])
            ]
            elements_block = (
                "[\n                "
                + ",\n                ".join(element_strs)
                + "\n             ]"
            )
            parts.append(f"elements: {elements_block}")
        if placement is not None:
            placement_block = self._placement_to_css_block(placement)
            if placement_block is not None:
                parts.append(f"placement: {placement_block}")
        if not parts:
            if not label.model_dump(exclude_none=True):
                lines.append("  label: { };")
            return lines
        if getattr(label, "alter", None) and placement is None:
            # Only the elements change: the label's placement stays as set
            lines.append(f"  label.{parts[0]};")
            return lines
        lines.append(f"  label: {{{'; '.join(parts)}}};")
        return lines

    def _placement_to_css_block(self, placement) -> str | None:
        """Render a ``LabelPlacement`` (``type``/``priority``/spacing) as CSCSS."""

        def _get(o, *keys):
            for k in keys:
                v = o.get(k) if isinstance(o, dict) else getattr(o, k, None)
                if v is not None:
                    return v
            return None

        parts = []
        placement_type = _get(placement, "placement_type", "type")
        if placement_type is not None:
            parts.append(f"type: {placement_type}")
        priority = _get(placement, "priority")
        if priority is not None:
            parts.append(f"priority: {self._format_unit_value(priority)}")
        min_spacing = _get(placement, "min_spacing", "minSpacing")
        if min_spacing is not None:
            parts.append(f"minSpacing: {self._format_unit_value(min_spacing)}")
        max_spacing = _get(placement, "max_spacing", "maxSpacing")
        if max_spacing is not None:
            parts.append(f"maxSpacing: {self._format_unit_value(max_spacing)}")
        for css_key, attr in (
            ("curvesWithLine", "curves_with_line"),
            ("alternate", "alternate"),
        ):
            flag = _get(placement, attr, css_key)
            if flag is not None:
                if isinstance(flag, bool):
                    text = str(flag).lower()
                else:
                    if hasattr(flag, "model_dump"):
                        flag = flag.model_dump(by_alias=True, exclude_none=True)
                    text = self._format_selector_expr(flag)
                parts.append(f"{css_key}: {text}")
        if not parts:
            return None
        return "{" + "; ".join(parts) + "}"

    def _font_to_css(self, font, inner_pad: str) -> str:
        """A ``font: { ... }`` property of a graphic, a marker, a label or a rule."""
        if isinstance(font, BaseModel):  # a Font model: its members that are set
            font = {
                name: value
                for name in type(font).model_fields
                if (value := getattr(font, name)) is not None
            }
        if not isinstance(font, dict):
            return f"font: {font}"
        fp = []
        for k, v in font.items():
            if k == "face" and isinstance(v, str):
                fv = quote_string(v)
            elif k == "color":
                fv = self._format_color(v)
            elif k == "size":
                # unit value, bare number, or a numeric expression
                # (e.g. viz.sd / 1000, OGC issue #115).
                fv = self._format_unit_value(v)
            elif k == "outline" and isinstance(v, (dict, BaseModel)):
                # Serialize outline as CSCSS inline object: {key: val; ...}
                if isinstance(v, BaseModel):
                    v = {
                        n: x
                        for n in type(v).model_fields
                        if (x := getattr(v, n)) is not None
                    }
                out_parts = []
                for ok, ov in v.items():
                    if ok == "color":
                        ovf = self._format_color(ov)
                    elif ok == "size":
                        ovf = self._format_unit_value(ov)
                    elif isinstance(ov, bool):
                        ovf = str(ov).lower()
                    else:
                        ovf = self._format_value(ov)
                    out_parts.append(f"{ok}: {ovf}")
                fv = "{" + "; ".join(out_parts) + "}"
            elif isinstance(v, bool):
                fv = str(v).lower()
            else:
                fv = self._format_value(v)
            fp.append(f"{k}: {fv}")
        font_inner = (";\n" + inner_pad + "   ").join(fp)
        return f"font: {{\n{inner_pad}   {font_inner};\n{inner_pad}}}"

    def _graphic_prop_lines(self, el, indent: int = 0) -> list[str]:
        """The ``name: value`` lines of a graphic element, ``alter`` included."""

        def _get(o, k):
            return o.get(k) if isinstance(o, dict) else getattr(o, k, None)

        inner_pad = " " * (indent + 3)

        prop_lines = []

        # alter (AlterMixin, every graphic element) — a bool from CS-JSON,
        # or the raw parsed string if _normalize_graphic_element's own
        # coercion was bypassed (e.g. a hand-built dict in a test).
        alter = _get(el, "alter")
        if alter is not None:
            alter_bool = alter if isinstance(alter, bool) else str(alter) == "true"
            prop_lines.append(f"alter: {str(alter_bool).lower()}")

        # position
        pos = _get(el, "position")
        if pos is not None:
            if hasattr(pos, "x") and hasattr(pos, "y"):
                prop_lines.append(
                    f"position: {self._format_axis_value(pos.x)} "
                    f"{self._format_axis_value(pos.y)}"
                )
            elif isinstance(pos, dict) and "x" in pos and "y" in pos:
                prop_lines.append(
                    f"position: {self._format_axis_value(pos['x'])} "
                    f"{self._format_axis_value(pos['y'])}"
                )

        # size (e.g. Dot.size)
        size = _get(el, "size")
        if isinstance(size, dict) and set(size) <= {"x", "y"} and size:
            # a point (an Image size): one member per axis, either can be left out
            for axis in ("x", "y"):
                if axis in size:
                    prop_lines.append(
                        f"size.{axis}: {self._format_unit_value(size[axis])}"
                    )
        elif isinstance(size, list) and len(size) == 2:
            prop_lines.append(
                f"size: {' '.join(self._format_unit_value(v) for v in size)}"
            )
        elif size is not None:
            prop_lines.append(f"size: {self._format_unit_value(size)}")

        # color
        color = _get(el, "color")
        if color is not None:
            prop_lines.append(f"color: {self._format_color(color)}")

        # fill / outline (2-shapes Circle) — inline nested style objects
        for shape_key in ("fill", "outline"):
            sv = _get(el, shape_key)
            if isinstance(sv, dict) and sv:
                parts = []
                for k, v in sv.items():
                    if k == "color":
                        vf = self._format_color(v)
                    elif k == "thickness":
                        # unit value, or a numeric expression (e.g.
                        # viz.sd / 1000, OGC issue #115) — never a bare
                        # single-key-dict guess, which would misread an
                        # expression dict like {"sysId": "viz.sd"} as a
                        # {unit: value} shortcut.
                        vf = self._format_unit_value(v)
                    elif isinstance(v, dict) and len(v) == 1:
                        unit, val = next(iter(v.items()))
                        vf = f"{val} {unit}"
                    elif isinstance(v, bool):
                        vf = str(v).lower()
                    else:
                        vf = v
                    parts.append(f"{k}: {vf}")
                prop_lines.append(f"{shape_key}: {{{'; '.join(parts)}}}")

        # radius (2-shapes Circle, Arc/SectorArc/ChordArc)
        radius = _get(el, "radius")
        if radius is not None:
            prop_lines.append(f"radius: {self._format_unit_value(radius)}")

        # width / height (2-shapes RectangleGraphic)
        for size_key in ("width", "height"):
            size_val = _get(el, size_key)
            if size_val is not None:
                prop_lines.append(f"{size_key}: {self._format_unit_value(size_val)}")

        # nodes (2-shapes ClosedPath) — no CartoSym-CSS syntax exists yet
        # for an array of unit points, so raise rather than silently drop
        # the polygon's vertex data (pycartosym issue #96).
        if _get(el, "nodes") is not None:
            raise NotImplementedError(
                "ClosedPath.nodes has no CartoSym-CSS write-back syntax "
                "in this codec"
            )

        # startAngle / deltaAngle (2-shapes Arc/SectorArc/ChordArc)
        for angle_key in ("startAngle", "deltaAngle"):
            angle = _get(el, angle_key)
            if angle is not None:
                if isinstance(angle, dict) and len(angle) == 1:
                    unit, val = next(iter(angle.items()))
                    prop_lines.append(f"{angle_key}: {val} {unit}")
                else:
                    prop_lines.append(f"{angle_key}: {angle}")

        # center (2-shapes Circle, Arc/SectorArc/ChordArc)
        center = _get(el, "center")
        if center is not None:
            if hasattr(center, "x") and hasattr(center, "y"):
                prop_lines.append(
                    f"center: {self._format_axis_value(center.x)} "
                    f"{self._format_axis_value(center.y)}"
                )
            elif isinstance(center, dict) and "x" in center and "y" in center:
                prop_lines.append(
                    f"center: {self._format_axis_value(center['x'])} "
                    f"{self._format_axis_value(center['y'])}"
                )

        # text — property ref → bare identifier; plain string → quoted
        text = _get(el, "text")
        if text is not None:
            if isinstance(text, dict) and "property" in text:
                prop_lines.append(f"text: {text['property']}")
            elif isinstance(text, str):
                prop_lines.append(f"text: {quote_string(text)}")
            elif isinstance(text, dict) and "op" in text:
                prop_lines.append(f"text: {self._format_selector_expr(text)}")
            else:
                prop_lines.append(f"text: {text}")

        # alignment
        alignment = _get(el, "alignment")
        if alignment is not None:
            if (
                isinstance(alignment, list)
                and len(alignment) == 2
                and any(isinstance(a, dict) for a in alignment)
            ):
                # alignment by expressions: block form, one expression per entry
                parts = [
                    a if isinstance(a, str) else self._expr_text(a) for a in alignment
                ]
                prop_lines.append(f"alignment: {{{parts[0]}, {parts[1]}}}")
            elif isinstance(alignment, list) and len(alignment) == 2:
                prop_lines.append(f"alignment: {alignment[0]} {alignment[1]}")
            elif isinstance(alignment, dict) and alignment:
                vals = list(alignment.values())
                prop_lines.append(f"alignment: {' '.join(str(v) for v in vals)}")
            # empty dict — emit nothing (no information to preserve)

        # transform (Part 2 Transform2D): orientation, scaling, translation
        transform = _get(el, "transform")
        if transform is not None:
            transform_parts = []
            orientation = _get(transform, "orientation")
            if hasattr(orientation, "model_dump"):
                orientation = orientation.model_dump(by_alias=True, exclude_none=True)
            if orientation is not None:
                if (
                    isinstance(orientation, dict)
                    and len(orientation) == 1
                    and next(iter(orientation)) in ("deg", "rad")
                ):
                    unit, val = next(iter(orientation.items()))
                    text = (
                        f"{val:g} {unit}"
                        if isinstance(val, (int, float))
                        else self._angle_expression_text(unit, val)
                    )
                elif isinstance(orientation, dict):
                    text = self._expr_text(orientation)
                else:
                    text = (
                        f"{orientation:g}"
                        if isinstance(orientation, (int, float))
                        else str(orientation)
                    )
                transform_parts.append(f"orientation: {text}")
            scaling = self._scaling_text(_get(transform, "scaling"))
            if scaling is not None:
                transform_parts.append(f"scaling: {scaling}")
            translation = _get(transform, "translation")
            if hasattr(translation, "x") and hasattr(translation, "y"):
                translation = {"x": translation.x, "y": translation.y}
            if isinstance(translation, dict) and {"x", "y"} <= translation.keys():
                transform_parts.append(
                    f"translation: {self._format_axis_value(translation['x'])} "
                    f"{self._format_axis_value(translation['y'])}"
                )
            if transform_parts:
                prop_lines.append(f"transform: {{{'; '.join(transform_parts)}}}")

        # position2D
        pos2d = _get(el, "position2D") or _get(el, "position_2d")
        if pos2d is not None:
            if isinstance(pos2d, dict) and pos2d:
                vals = list(pos2d.values())
                prop_lines.append(f"position2D: {' '.join(str(v) for v in vals)}")
            elif isinstance(pos2d, list) and len(pos2d) == 2:
                prop_lines.append(f"position2D: {pos2d[0]} {pos2d[1]}")
            # empty dict — emit nothing (no information to preserve)

        # font
        font = _get(el, "font")
        if font is not None:
            prop_lines.append(self._font_to_css(font, inner_pad))

        # image resource (Image type)
        image = _get(el, "image")
        if image is not None:
            res_parts = []
            for k in ("url", "path", "id", "type", "ext", "sprite"):
                v = _get(image, k)
                if isinstance(v, str):
                    res_parts.append(f"{k}: {quote_string(v)}")
                elif v is not None:
                    res_parts.append(f"{k}: {self._format_value(v)}")
            if res_parts:
                prop_lines.append(f"image: {{{'; '.join(res_parts)}}}")

        # hotSpot — list of {unit: val} → "val unit val unit ..."
        hot_spot = _get(el, "hotSpot") or _get(el, "hot_spot")
        if hot_spot is not None:
            if isinstance(hot_spot, list):
                parts = []
                for item in hot_spot:
                    if isinstance(item, dict) and len(item) == 1:
                        unit, val = next(iter(item.items()))
                        parts.append(f"{val} {unit}")
                    elif hasattr(item, "value") and hasattr(item, "unit"):
                        parts.append(f"{item.value} {item.unit}")
                    else:
                        parts.append(str(item))
                prop_lines.append(f"hotSpot: {' '.join(parts)}")
            else:
                prop_lines.append(f"hotSpot: {hot_spot}")

        # tint / blackTint / alphaThreshold
        tint = _get(el, "tint")
        if tint is not None:
            prop_lines.append(f"tint: {self._format_color(tint)}")

        black_tint = _get(el, "blackTint") or _get(el, "black_tint")
        if black_tint is not None:
            prop_lines.append(f"blackTint: {self._format_color(black_tint)}")

        alpha_threshold = _get(el, "alphaThreshold") or _get(el, "alpha_threshold")
        if alpha_threshold is not None:
            prop_lines.append(f"alphaThreshold: {alpha_threshold}")

        # A multi graphic's own graphics, and a GraphicInstance's element
        # (Part 2: multi graphics nest).
        nested = _get(el, "elements")
        if isinstance(nested, list) and nested:
            children = ",\n".join(
                f"{inner_pad}   "
                + self._graphic_element_to_css_block(c, indent=indent + 6)
                for c in nested
            )
            prop_lines.append(f"elements: [\n{children}\n{inner_pad}]")
        instance = _get(el, "element")
        if instance is not None and _get(instance, "type") is not None:
            block = self._graphic_element_to_css_block(instance, indent=indent + 3)
            prop_lines.append(f"element: {block}")

        # opacity — the element's own AbstractGraphic.opacity, independent
        # of any font block. Only suppressed if *font itself* already
        # carries its own "opacity" key (an actual duplicate to avoid, per
        # a font sub-block that has one) — not merely because a font block
        # was emitted at all, which used to drop a genuine, unrelated
        # element opacity whenever a font was also present.
        opacity = _get(el, "opacity")
        font_has_own_opacity = isinstance(font, dict) and "opacity" in font
        if opacity is not None and not font_has_own_opacity:
            prop_lines.append(f"opacity: {self._format_value(opacity)}")

        return prop_lines

    def _graphic_element_to_css_block(self, el, indent: int = 0) -> str:
        """Render a single graphic element as a CSS block, e.g. ``Dot { ... }``."""

        def _get(o, k):
            return o.get(k) if isinstance(o, dict) else getattr(o, k, None)

        el_type = _get(el, "type") or "Graphic"
        pad = " " * indent
        inner_pad = " " * (indent + 3)
        prop_lines = self._graphic_prop_lines(el, indent)

        body = (";\n" + inner_pad).join(prop_lines)
        if prop_lines:
            body += ";"
        comment = _get(el, "$comment") or _get(el, "comment")
        if comment:
            body = f"\n{inner_pad}".join(self._comment_lines(comment)) + (
                f"\n{inner_pad}{body}" if body else ""
            )
        return f"{el_type} {{\n{inner_pad}{body}\n{pad}}}"

    def _format_color(self, color) -> str:
        """Format a color value for CSCSS output.

        - [r, g, b] integer array → '#rrggbb' hex
        - {r, g, b} object → '#rrggbb' hex
        - named color string → as-is
        """
        if isinstance(color, list) and len(color) == 3:
            try:
                return f"#{int(color[0]):02x}{int(color[1]):02x}{int(color[2]):02x}"
            except (TypeError, ValueError):
                pass
        if isinstance(color, dict) and all(k in color for k in ("r", "g", "b")):
            try:
                return "#{:02x}{:02x}{:02x}".format(
                    int(color["r"]), int(color["g"]), int(color["b"])
                )
            except (TypeError, ValueError):
                pass
        texts: dict[str, str] = {}
        expr = self._format_numeric_expression(self._color_branches(color, texts))
        if expr is not None:  # e.g. a reference to a variable: @c
            for placeholder, text in texts.items():
                expr = expr.replace(placeholder, text)
            return expr
        if isinstance(color, list) or (
            isinstance(color, dict) and ("r" in color or "alter" in color)
        ):
            raise NotImplementedError(
                "A color with an expression as a component, or one that only "
                f"overrides some of r, g and b, has no CartoSym-CSS form: {color!r}"
            )
        return str(color)

    def _color_branches(self, color, texts: dict[str, str]):
        """Make the colors of a conditional expression writable as bare text.

        The branches of ``a ? #d0483a : red`` are ``[r, g, b]`` arrays or web color
        names in CartoSym-JSON. Each is replaced by a placeholder property whose
        text goes in *texts*, so that it is written as ``#rrggbb`` or the name,
        not as an array, a quoted string or a quoted property.
        """
        if hasattr(color, "model_dump"):
            color = color.model_dump(exclude_none=True, by_alias=True)
        if not (isinstance(color, dict) and color.get("op") == "?:"):
            return color
        names = {c.value for c in WebColorName}

        def branch(arg):
            text = None
            if isinstance(arg, list) and len(arg) == 3:
                text = self._format_color(arg)
            elif isinstance(arg, str) and arg in names:
                text = arg
            if text is None:
                return self._color_branches(arg, texts)
            placeholder = f"colorbranch{len(texts)}x"
            texts[placeholder] = text
            return {"property": placeholder}

        args = color["args"]
        return {**color, "args": [args[0], *(branch(a) for a in args[1:])]}

    def _format_value(self, value) -> str:
        """Format a scalar property value: an expression as text, else ``str``."""
        return self._format_numeric_expression(value) or str(value)

    def _format_numeric_expression(self, value) -> str | None:
        """Render an expression (CQL2-JSON or typed model) as CartoSym-CSS text.

        E.g. ``viz.sd / 1000``, ``lanes > 2 ? 6 px : 2 px``. Returns ``None``
        if ``value`` isn't an expression (a plain unit value/number instead).
        """
        if hasattr(value, "model_dump") and not hasattr(value, "unit"):
            value = value.model_dump(exclude_none=True)
        if not isinstance(value, dict):
            return None
        if (
            "sysId" in value
            or "property" in value
            or "op" in value
            or "variable" in value
        ):
            return self._format_selector_expr(value)
        if len(value) == 1 and next(iter(value)) in _UNIT_KEYS:
            return self._format_selector_expr(value)
        return None

    def _format_axis_value(self, v) -> str:
        """Format one ``UnitPoint`` coordinate: a number, or a bare property.

        A property reference (``{"property": "sd"}`` / ``PropertyRef``)
        formats as its identifier, unquoted — mirrors
        ``models/symbolizers.py::UnitPoint``'s own coordinate parsing (see
        that module for why arithmetic/system-identifier coordinates are
        out of scope here).
        """
        if isinstance(v, dict) and "property" in v:
            return str(v["property"])
        if hasattr(v, "property"):
            return str(v.property)
        if hasattr(v, "unit") or (
            isinstance(v, dict) and len(v) == 1 and next(iter(v)) in _UNIT_ABBREVIATIONS
        ):
            return self._format_unit_value(v)
        return str(v)

    def _format_dash_length(self, length) -> str:
        """Format a dash length: a bare number (pixels) or a unit value."""
        if isinstance(length, (int, float)):
            return str(length)
        return self._format_unit_value(length)

    def _format_unit_value(self, uv) -> str:
        """Format a UnitValue as CSCSS syntax, e.g. '2.0 px'.

        Also accepts a ``{unit: val}`` dict, or a numeric expression (e.g.
        ``viz.sd / 1000``).
        """
        expr = self._format_numeric_expression(uv)
        if expr is not None:
            return expr
        if hasattr(uv, "value") and hasattr(uv, "unit"):
            unit_str = uv.unit.value if hasattr(uv.unit, "value") else str(uv.unit)
            if isinstance(uv.value, dict):  # unit around an expression
                return self._format_selector_expr({unit_str: uv.value})
            return f"{uv.value} {cscss_unit(unit_str)}"
        if isinstance(uv, dict) and len(uv) == 1:
            unit, val = next(iter(uv.items()))
            return f"{val} {cscss_unit(unit)}"
        return str(uv)

    def _format_angle_value(self, v) -> str:
        """Format an Angle/FlexibleAngle as a bare CartoSym-CSS number.

        The grammar's ``UNIT`` token has no angle unit (no ``deg``/``rad``)
        — an angle can only be written as a unitless number, which
        ``FlexibleAngle`` itself already treats as "assumed degrees". A
        radian ``Angle`` can't be represented without silently changing
        its unit tag, so that raises instead.

        Raises:
            NotImplementedError: If ``v`` is an ``Angle`` in radians.
        """
        expr = self._format_numeric_expression(v)
        if expr is not None:
            return expr
        if hasattr(v, "value") and hasattr(v, "unit"):
            unit = v.unit.value if hasattr(v.unit, "value") else str(v.unit)
            if unit not in ("deg", "degrees"):
                raise NotImplementedError(
                    f"angle unit {unit!r}: only degrees are representable "
                    "in CartoSym-CSS (no angle-unit grammar token)"
                )
            return str(v.value)
        return str(v)

    def _format_stipple(self, stipple) -> str:
        """A stipple: its name, or its 32 rows as ``[ #88888888, ... ]``."""
        if isinstance(stipple, list):
            return "[" + ", ".join(f"#{row:08X}" for row in stipple) + "]"
        return self._format_value(stipple)

    def _fill_pattern_block(self, obj, field_formatters: dict) -> str:
        """Render a Hatch/RandomDots sub-object as a ``{...}`` block."""

        def _get(o, k):
            return o.get(k) if isinstance(o, dict) else getattr(o, k, None)

        parts = []
        for field, formatter in field_formatters.items():
            v = _get(obj, field)
            if v is not None:
                parts.append(f"{field}: {formatter(v)}")
        return "{" + "; ".join(parts) + "}"

    def _fill_to_css(self, fill) -> list:
        """Convert Fill model to CSS lines, including pattern fills.

        Raises:
            NotImplementedError: If a pattern field (``hatch``/
                ``randomDots``/``stipple``/``pattern``) is combined with
                ``alter`` — there is no ``fill.hatch: ...`` dot-notation
                grammar syntax, only the compound ``fill: {...}`` block
                form used below (same restriction color/opacity already
                have in alter mode).
        """

        def _get(o, k):
            return o.get(k) if isinstance(o, dict) else getattr(o, k, None)

        color = getattr(fill, "color", None)
        opacity = getattr(fill, "opacity", None)
        is_alter = getattr(fill, "alter", None)
        hatch = _get(fill, "hatch")
        random_dots = _get(fill, "random_dots")
        stipple = _get(fill, "stipple")
        pattern = _get(fill, "pattern")

        if is_alter:
            for value, name in (
                (hatch, "hatch"),
                (random_dots, "randomDots"),
                (stipple, "stipple"),
                (pattern, "pattern"),
            ):
                if value is not None:
                    raise NotImplementedError(
                        f"fill.{name}: not yet written back to CartoSym-CSS "
                        "in alter mode (no dot-notation grammar syntax for it)"
                    )
            lines = []
            if color is not None:
                lines.append(f"  fill.color: {self._format_color(color)};")
            if opacity is not None:
                lines.append(f"  fill.opacity: {self._format_value(opacity)};")
            return lines

        # Normal mode: always use a compound block to avoid injecting
        # alter on re-parse
        parts = []
        if color is not None:
            parts.append(f"color: {self._format_color(color)}")
        if opacity is not None:
            parts.append(f"opacity: {self._format_value(opacity)}")
        if hatch is not None:
            block = self._fill_pattern_block(
                hatch,
                {
                    "width": self._format_unit_value,
                    "angle": self._format_angle_value,
                    "distance": self._format_unit_value,
                },
            )
            parts.append(f"hatch: {block}")
        if random_dots is not None:
            block = self._fill_pattern_block(
                random_dots, {"density": self._format_value}
            )
            parts.append(f"randomDots: {block}")
        if stipple is not None:
            parts.append(f"stipple: {self._format_stipple(stipple)}")
        if pattern is not None:
            parts.append(f"pattern: {self._graphic_element_to_css_block(pattern)}")

        if not parts:
            return []
        return [f"  fill: {{{'; '.join(parts)}}};"]

    def _stroke_to_css(self, stroke) -> list:
        """Convert Stroke model to CSS lines.

        Raises:
            NotImplementedError: If the dash pattern is not an array of numbers.
        """

        def _get(o, attr, alias):
            if isinstance(o, dict):
                return o.get(alias, o.get(attr))
            return getattr(o, attr, None)

        color = getattr(stroke, "color", None)
        width = getattr(stroke, "width", None)
        opacity = getattr(stroke, "opacity", None)
        is_alter = getattr(stroke, "alter", None)

        props: list[tuple[str, str]] = []
        if color is not None:
            props.append(("color", self._format_color(color)))
        if width is not None:
            props.append(("width", self._format_unit_value(width)))
        if opacity is not None:
            props.append(("opacity", self._format_value(opacity)))
        for attr, alias in (("cap", "cap"), ("join", "join")):
            value = _get(stroke, attr, alias)
            if value is not None:
                props.append((alias, str(getattr(value, "value", value))))
        dash = _get(stroke, "dash_pattern", "dashPattern")
        if dash is not None:
            if not isinstance(dash, list):
                raise NotImplementedError(
                    "stroke.dashPattern: only an array of numbers is written "
                    "back to CartoSym-CSS"
                )
            items = ", ".join(self._format_dash_length(d) for d in dash)
            props.append(("dashPattern", f"[{items}]"))
        dash_offset = _get(stroke, "dash_offset", "dashOffset")
        if dash_offset is not None:
            props.append(("dashOffset", self._format_unit_value(dash_offset)))
        pattern = _get(stroke, "pattern", "pattern")
        if pattern is not None:
            props.append(("pattern", self._graphic_element_to_css_block(pattern)))
        for attr, alias in (
            ("pattern_gap", "patternGap"),
            ("pattern_initial_gap", "patternInitialGap"),
        ):
            gap = _get(stroke, attr, alias)
            if gap is not None:
                props.append((alias, self._format_unit_value(gap)))
        for attr, alias, css_name in (
            ("casing", "casing", "casing"),
            ("center_line", "center", "center"),
        ):
            styling = _get(stroke, attr, alias)
            if styling is not None:
                props.append((css_name, self._stroke_styling_to_css(styling, _get)))

        if not props:
            return []
        if is_alter:
            # Alter mode: use dot-notation
            return [f"  stroke.{name}: {value};" for name, value in props]
        # Normal mode: always use compound block to avoid injecting alter on re-parse
        return [f"  stroke: {{{'; '.join(f'{n}: {v}' for n, v in props)}}};"]

    def _stroke_styling_to_css(self, styling, _get) -> str:
        """Write a ``casing`` / ``center`` StrokeStyling as a ``{...}`` block."""
        parts = []
        color = _get(styling, "color", "color")
        width = _get(styling, "width", "width")
        opacity = _get(styling, "opacity", "opacity")
        cap = _get(styling, "cap", "cap")
        if color is not None:
            parts.append(f"color: {self._format_color(color)}")
        if width is not None:
            parts.append(f"width: {self._format_unit_value(width)}")
        if opacity is not None:
            parts.append(f"opacity: {self._format_value(opacity)}")
        if cap is not None:
            parts.append(f"cap: {self._format_value(cap)}")
        return "{" + "; ".join(parts) + "}"

    def _fix_unit_values(self, data):
        """Fix this node's own unit-value shape in place, if any.

        Converts a ``{"value": v, "unit": u}`` dict to the schema's
        ``{u: v}`` form, or a raw ``"8.0 m"`` string on a known
        unit-bearing key to that same ``{unit: value}`` form. No longer
        recurses — :meth:`_postprocess_csjson` owns the tree traversal.
        """
        # Check if this looks like a unit value with value/unit structure
        if "value" in data and "unit" in data and len(data) == 2:
            # This is a unit value that should be converted to {unit: value} format
            value = data["value"]
            unit = data["unit"]
            # A UnitValue nested under an Any-typed field (e.g.
            # Marker.elements) reaches here as {"value": v, "unit": <enum>}
            # — Pydantic's own model_dump() doesn't invoke UnitValue's
            # model_dump() override (a plain Python method, not a
            # @model_serializer) for a nested-under-Any instance, so the
            # raw UnitType enum member leaks through instead of its "px"
            # string. Unwrap it before using it as the dict key.
            if hasattr(unit, "value"):
                unit = unit.value
            # Replace the dict contents with the correct format
            data.clear()
            data[unit] = value
            return

        # Check for string values that should be unit values
        # Common properties that should have unit values
        unit_properties = [
            "width",
            "height",
            "size",
            "radius",
            "thickness",
            "distance",
            "spacing",
            "startAngle",
            "deltaAngle",
        ]
        for key, value in list(data.items()):
            if key in unit_properties and isinstance(value, str):
                # Try to parse "value unit" format like "8.0 m"
                converted = self._parse_unit_string(value)
                if converted is not None:
                    data[key] = converted

    def _parse_unit_string(self, value_str: str):
        """Parse a string like '8.0 m' or '5 px' into {unit: value} format."""
        if not isinstance(value_str, str):
            return None

        parts = value_str.strip().split()
        if len(parts) == 2:
            try:
                # Parse the numeric value
                num_value = float(parts[0]) if "." in parts[0] else int(parts[0])
                unit = json_unit(parts[1])
                # Valid units according to JSON schema
                valid_units = ["px", "mm", "cm", "in", "pt", "em", "pc", "m", "ft"]
                if unit in valid_units:
                    return {unit: num_value}
            except ValueError:
                pass
        return None
