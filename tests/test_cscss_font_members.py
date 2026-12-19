"""A `font` on the Symbolizer, a marker or a label, in CartoSym-CSS and -JSON."""

from __future__ import annotations

import json
from pathlib import Path

import pytest
from jsonschema import Draft202012Validator

from pycartosym.converter import Converter

_SCHEMA = json.loads(
    (
        Path(__file__).parent.parent
        / "src"
        / "pycartosym"
        / "schemas"
        / "CartoSym-JSON.schema.json"
    ).read_text(encoding="utf-8")
)

_TEXT = "elements: [ Text { text: 'a' } ]"
_CASES = {
    "symbolizer": (
        f"Huts {{ font: {{ face: 'Arial', size: 10 pt }}; marker: {{ {_TEXT} }}; }}",
        lambda s: s["font"],
        {"face": "Arial", "size": {"pt": 10}},
    ),
    "marker": (
        f"Huts {{ marker: {{ font: {{ size: 14 pt }}, {_TEXT} }}; }}",
        lambda s: s["marker"]["font"],
        {"size": {"pt": 14}},
    ),
    "label": (
        f"Huts {{ label: {{ font: {{ size: 14 pt; bold: true }}; {_TEXT} }}; }}",
        lambda s: s["label"]["font"],
        {"size": {"pt": 14}, "bold": True},
    ),
}


def _symbolizer(data: dict) -> dict:
    return data["stylingRules"][0]["symbolizer"]


@pytest.mark.parametrize("name", _CASES)
def test_a_font_is_read(name):
    source, pick, expected = _CASES[name]
    data = Converter().cscss_to_csjson(source)
    assert pick(_symbolizer(data)) == expected
    assert Draft202012Validator(_SCHEMA).is_valid(data)


@pytest.mark.parametrize("name", _CASES)
def test_a_font_survives_a_round_trip(name):
    source, _, _ = _CASES[name]
    converter = Converter()
    data = converter.cscss_to_csjson(source)
    assert converter.cscss_to_csjson(converter.csjson_to_cscss(data)) == data


@pytest.mark.parametrize(
    "size", ["2", "2 px", "viz.sd > 1000 ? 1 : 2"], ids=["number", "px", "expression"]
)
def test_a_label_font_outline_takes_size_and_opacity(size):
    """``label.font`` is validated by the model, unlike a ``Text`` element's font."""
    source = (
        "{ label: { font: { outline: "
        f"{{ size: {size}; opacity: 0.5; color: white }} }} }}; }}"
    )
    converter = Converter()
    data = converter.cscss_to_csjson(source)
    outline = _symbolizer(data)["label"]["font"]["outline"]
    assert sorted(outline) == ["color", "opacity", "size"]
    assert outline["opacity"] == 0.5
    assert Draft202012Validator(_SCHEMA).is_valid(data)
    assert converter.cscss_to_csjson(converter.csjson_to_cscss(data)) == data
