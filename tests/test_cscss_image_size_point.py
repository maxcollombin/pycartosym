"""An Image `size` can be a point: both axes, or one of them."""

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


def _image(size: str) -> str:
    return (
        "Huts { marker: { elements: [ Image { image: { url: 'hut.png' }, "
        f"{size} }} ] }}; }}"
    )


@pytest.mark.parametrize(
    ("size", "expected"),
    [
        ("size: 6 mm", {"mm": 6}),
        ("size: 6 mm 4 mm", {"x": {"mm": 6}, "y": {"mm": 4}}),
        ("size.x: 6 mm", {"x": {"mm": 6}}),
        ("size.y: 4 mm", {"y": {"mm": 4}}),
        ("size.x: 6 mm; size.y: 4 mm", {"x": {"mm": 6}, "y": {"mm": 4}}),
    ],
)
def test_an_image_size_is_read_and_survives_a_round_trip(size, expected):
    converter = Converter()
    data = converter.cscss_to_csjson(_image(size))
    element = data["stylingRules"][0]["symbolizer"]["marker"]["elements"][0]
    assert element["size"] == expected
    assert Draft202012Validator(_SCHEMA).is_valid(data)
    assert converter.cscss_to_csjson(converter.csjson_to_cscss(data)) == data
