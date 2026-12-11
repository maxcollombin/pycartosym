"""Density random dot fills and stipple fills (OGC cartographic-symbology#301)."""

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

_ROWS = [0x88888888, 0, 0, 0] * 8
_BITMASK = "[" + ", ".join(f"#{row:08X}" for row in _ROWS) + "]"

_CASES = [
    (
        "fill: { color: #5e8f52; randomDots: { density: 0.3 } }",
        "randomDots",
        {"density": 0.3},
    ),
    (f"fill: {{ color: #5e8f52; stipple: {_BITMASK} }}", "stipple", _ROWS),
    ("fill: { stipple: veryHeavy }", "stipple", "veryHeavy"),
    ("fill: { stipple: faint }", "stipple", "faint"),
]


@pytest.mark.parametrize(("fill", "key", "expected"), _CASES)
def test_the_fill_is_read_and_survives_a_round_trip(fill, key, expected):
    converter = Converter()
    data = converter.cscss_to_csjson(f"Landcover {{ {fill}; }}")
    written = data["stylingRules"][0]["symbolizer"]["fill"]
    assert written[key] == expected
    assert Draft202012Validator(_SCHEMA).is_valid(data)
    assert converter.cscss_to_csjson(converter.csjson_to_cscss(data)) == data


def test_a_dotpattern_is_not_a_fill_property(caplog):
    source = "L { fill: { dotpattern: { distance: 4 px } }; }"
    with caplog.at_level("WARNING"):
        data = Converter().cscss_to_csjson(source)
    assert "dotpattern" not in json.dumps(data)
    assert "fill.dotpattern: not supported" in caplog.text
