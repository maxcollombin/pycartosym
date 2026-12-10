"""A `cap` inside a stroke's `casing` or `center`."""

from __future__ import annotations

import json
from pathlib import Path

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

_SOURCE = (
    "l { stroke: { color: #ffffff; width: 3 px; cap: round; "
    "casing: { color: #000000; width: 1 px; cap: butt }; "
    "center: { width: 1 px; cap: square } }; }"
)


def test_the_cap_of_a_casing_and_a_center_is_read():
    data = Converter().cscss_to_csjson(_SOURCE)
    stroke = data["stylingRules"][0]["symbolizer"]["stroke"]
    assert stroke["cap"] == "round"
    assert stroke["casing"]["cap"] == "butt"
    assert stroke["center"]["cap"] == "square"
    assert Draft202012Validator(_SCHEMA).is_valid(data)


def test_the_cap_of_a_casing_and_a_center_survives_a_round_trip():
    converter = Converter()
    data = converter.cscss_to_csjson(_SOURCE)
    css = converter.csjson_to_cscss(data)
    assert "cap: butt" in css and "cap: square" in css
    assert converter.cscss_to_csjson(css) == data
