"""A marker's `placement.at` (opengeospatial/cartographic-symbology#314)."""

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

_DOT = "elements: [ Dot { size: 4 px } ]"


@pytest.mark.parametrize(
    ("source", "at"),
    [
        (
            f"Roads {{ marker: {{ {_DOT}; placement: {{ at: [ vertices ] }} }}; }}",
            ["vertices"],
        ),
        (
            f"Roads {{ marker: {{ {_DOT}; placement: {{ at: [ first, last ] }} }}; }}",
            ["first", "last"],
        ),
        ("Roads { marker: { placement: { at: [ centroids ] } }; }", ["centroids"]),
    ],
)
def test_a_marker_placement_is_read_and_survives_a_round_trip(source, at):
    converter = Converter()
    data = converter.cscss_to_csjson(source)
    marker = data["stylingRules"][0]["symbolizer"]["marker"]
    assert marker["placement"] == {"at": at}
    assert Draft202012Validator(_SCHEMA).is_valid(data)
    assert converter.cscss_to_csjson(converter.csjson_to_cscss(data)) == data


def test_a_marker_placement_in_cs_json_is_accepted():
    data = {
        "stylingRules": [
            {
                "symbolizer": {
                    "marker": {
                        "elements": [{"type": "Dot", "size": {"px": 4}}],
                        "placement": {"at": ["interior"]},
                    }
                }
            }
        ]
    }
    assert "interior" in Converter().csjson_to_cscss(data)


def test_an_empty_marker_at_list_survives_a_round_trip():
    converter = Converter()
    source = f"Roads {{ marker: {{ {_DOT}; placement: {{ at: [ ] }} }}; }}"
    data = converter.cscss_to_csjson(source)
    assert data["stylingRules"][0]["symbolizer"]["marker"]["placement"] == {"at": []}
    assert converter.cscss_to_csjson(converter.csjson_to_cscss(data)) == data


@pytest.mark.parametrize("at", ["[ ]", "null"])
def test_a_marker_placed_nowhere_is_valid_and_round_trips(at):
    converter = Converter()
    source = f"Roads {{ marker: {{ {_DOT}; placement: {{ at: {at} }} }}; }}"
    data = converter.cscss_to_csjson(source)
    placement = data["stylingRules"][0]["symbolizer"]["marker"]["placement"]
    assert placement == {"at": [] if at == "[ ]" else None}
    assert Draft202012Validator(_SCHEMA).is_valid(data)
    assert converter.cscss_to_csjson(converter.csjson_to_cscss(data)) == data


def test_a_marker_at_null_in_cs_json_is_written_as_null():
    data = {
        "stylingRules": [
            {
                "symbolizer": {
                    "marker": {
                        "elements": [{"type": "Dot", "size": {"px": 4}}],
                        "placement": {"at": None},
                    }
                }
            }
        ]
    }
    assert "at: null" in Converter().csjson_to_cscss(data)
