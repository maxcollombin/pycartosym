"""More combinations of rules than layers: MapLibre ``case`` expressions."""

from __future__ import annotations

import itertools
from typing import Any

import pytest

from pycartosym.codecs import _cascade as cascade
from pycartosym.codecs import get_codec
from pycartosym.converter import Converter

_CSS = """
Roads
{
   stroke: { width: 2 px; };
   [kind = 'a'] { stroke: { color: red; }; }
   [size > 1] { stroke: { width: 5 px; }; }
   [level = 1] { stroke: { color: blue; }; }
   [level = 2] { stroke: { width: 7 px; }; }
}
"""


def _evaluate(expr: Any, feature: dict[str, Any]) -> Any:
    if not isinstance(expr, list):
        return expr
    op, *args = expr
    if op == "get":
        return feature[args[0]]
    if op == "case":
        for condition, value in zip(args[:-1:2], args[1:-1:2]):
            if _evaluate(condition, feature):
                return _evaluate(value, feature)
        return _evaluate(args[-1], feature)
    values = [_evaluate(a, feature) for a in args]
    if op == "==":
        return values[0] == values[1]
    if op == ">":
        return values[0] > values[1]
    if op == "any":
        return any(values)
    if op == "all":
        return all(values)
    if op == "!":
        return not values[0]
    raise AssertionError(op)


def test_one_layer_draws_what_the_rules_resolve(monkeypatch):
    monkeypatch.setattr(cascade, "_MAX_PASS_STATES", 3)
    style = Converter().parser.parse_string_to_pydantic(_CSS)
    layers = get_codec("maplibre").writer.write(style)["layers"]
    assert len(layers) == 1
    paint = layers[0]["paint"]
    for kind, size, level in itertools.product("ab", (1, 2), (0, 1, 2)):
        feature = {"kind": kind, "size": size, "level": level}
        color = "blue" if level == 1 else "red" if kind == "a" else "#000000"
        width = 7 if level == 2 else 5 if size > 1 else 2
        assert _evaluate(paint["line-color"], feature) == color, feature
        assert _evaluate(paint["line-width"], feature) == width, feature


def test_the_layers_are_unchanged_below_the_limit():
    style = Converter().parser.parse_string_to_pydantic(_CSS)
    layers = get_codec("maplibre").writer.write(style)["layers"]
    assert len(layers) > 1
    assert "case" not in str(layers)


def test_a_dash_pattern_cannot_depend_on_the_data(monkeypatch, caplog):
    """The layers are then truncated, as before."""
    monkeypatch.setattr(cascade, "_MAX_PASS_STATES", 3)
    css = _CSS.replace("width: 7 px;", "width: 7 px; dashPattern: [2, 2];")
    style = Converter().parser.parse_string_to_pydantic(css)
    with caplog.at_level("WARNING"):
        layers = get_codec("maplibre").writer.write(style)["layers"]
    assert len(layers) > 1
    assert "3" in caplog.text


@pytest.mark.parametrize("target", ["sld"])
def test_sld_is_unchanged(monkeypatch, target):
    monkeypatch.setattr(cascade, "_MAX_PASS_STATES", 3)
    style = Converter().parser.parse_string_to_pydantic(_CSS)
    assert get_codec(target).writer.write(style).count("<se:Rule>") > 1
