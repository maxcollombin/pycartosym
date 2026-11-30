"""SLD 1.0 ColorMap types ``values`` / ``intervals`` and per-entry opacity (#308)."""

from __future__ import annotations

import json
import logging
from pathlib import Path

import pytest
from jsonschema import validate

from pycartosym.codecs import get_codec
from pycartosym.converter import Converter

SCHEMA = (
    Path(__file__).resolve().parent.parent
    / "src/pycartosym/schemas/CartoSym-JSON.schema.json"
)
V = {"property": "landuse"}


def _sld(color_map: str, channel: str = "landuse") -> str:
    selection = (
        f"<ChannelSelection><GrayChannel><SourceChannelName>{channel}"
        "</SourceChannelName></GrayChannel></ChannelSelection>"
        if channel
        else ""
    )
    return f"""<?xml version="1.0" encoding="UTF-8"?>
<StyledLayerDescriptor version="1.0.0" xmlns="http://www.opengis.net/sld">
  <NamedLayer><Name>l</Name><UserStyle><FeatureTypeStyle><Rule>
    <RasterSymbolizer>{selection}{color_map}</RasterSymbolizer>
  </Rule></FeatureTypeStyle></UserStyle></NamedLayer>
</StyledLayerDescriptor>"""


def _symbolizer(xml: str) -> dict:
    style = get_codec("sld:1.0.0").read(xml)
    return style.to_dict()["stylingRules"][0]["symbolizer"]


def _cond(op: str, q: float) -> dict:
    return {"op": op, "args": [V, q]}


def test_values_draw_only_the_listed_values():
    sym = _symbolizer(
        _sld(
            '<ColorMap type="values">'
            '<ColorMapEntry color="#476BA1" quantity="11"/>'
            '<ColorMapEntry color="#DDC9C9" quantity="21"/>'
            '<ColorMapEntry color="#38814E" quantity="41"/>'
            "</ColorMap>"
        )
    )
    assert sym == {
        "colorChannels": {
            "op": "?:",
            "args": [
                _cond("=", 11),
                [0.2784, 0.4196, 0.6314],
                {
                    "op": "?:",
                    "args": [
                        _cond("=", 21),
                        [0.8667, 0.7882, 0.7882],
                        [0.2196, 0.5059, 0.3059],
                    ],
                },
            ],
        },
        "alphaChannel": {
            "op": "?:",
            "args": [{"op": "in", "args": [V, [11, 21, 41]]}, 1, 0],
        },
    }


def test_intervals_take_the_colour_of_the_upper_entry():
    sym = _symbolizer(
        _sld(
            '<ColorMap type="intervals">'
            '<ColorMapEntry color="#2171B5" quantity="0" opacity="0"/>'
            '<ColorMapEntry color="#FB6A4A" quantity="3"/>'
            '<ColorMapEntry color="#A50F15" quantity="10"/>'
            "</ColorMap>"
        )
    )
    assert sym["colorChannels"] == {
        "op": "?:",
        "args": [
            _cond("<", 0),
            [0.1294, 0.4431, 0.7098],
            {
                "op": "?:",
                "args": [
                    _cond("<", 3),
                    [0.9843, 0.4157, 0.2902],
                    [0.6471, 0.0588, 0.0824],
                ],
            },
        ],
    }
    # cells below 0 transparent, from 10 up not drawn
    assert sym["alphaChannel"] == {
        "op": "?:",
        "args": [
            _cond("<", 0),
            0,
            {
                "op": "?:",
                "args": [
                    _cond("<", 3),
                    1,
                    {"op": "?:", "args": [_cond("<", 10), 1, 0]},
                ],
            },
        ],
    }


def test_the_result_is_valid_cartosym():
    style = get_codec("sld:1.0.0").read(
        _sld(
            '<ColorMap type="values"><ColorMapEntry color="#476BA1" quantity="11"/>'
            "</ColorMap>"
        )
    )
    validate(style.to_dict(), json.loads(SCHEMA.read_text(encoding="utf-8")))
    css = Converter().style_to_cscss(style)
    assert "colorChannels:" in css and "alphaChannel:" in css


def test_labels_are_reported(caplog):
    with caplog.at_level(logging.WARNING):
        _symbolizer(
            _sld(
                '<ColorMap type="values">'
                '<ColorMapEntry color="#476BA1" quantity="11" label="Water"/>'
                "</ColorMap>"
            )
        )
    assert "Water" in caplog.text


@pytest.mark.parametrize(
    "color_map, channel, message",
    [
        (
            '<ColorMap type="values"><ColorMapEntry color="#000000" quantity="1"/>'
            "</ColorMap>",
            "",
            "GrayChannel",
        ),
        (
            '<ColorMap type="intervals"><ColorMapEntry color="#000000" quantity="1"/>'
            '<ColorMapEntry color="#FFFFFF" quantity="1"/></ColorMap>',
            "b",
            "strictly increase",
        ),
        (
            '<ColorMap type="values"><ColorMapEntry color="#000000" quantity="1"/>'
            '<ColorMapEntry color="#FFFFFF" quantity="1"/></ColorMap>',
            "b",
            "repeated",
        ),
    ],
)
def test_unmappable_forms_raise(color_map, channel, message):
    with pytest.raises(NotImplementedError, match=message):
        _symbolizer(_sld(color_map, channel))


def test_ramp_entry_opacity_reads_as_an_opacity_map():
    sym = _symbolizer(
        _sld(
            "<ColorMap>"
            '<ColorMapEntry color="#FFCC32" quantity="-300" opacity="0"/>'
            '<ColorMapEntry color="#3645CC" quantity="0"/>'
            "</ColorMap>",
            "",
        )
    )
    assert sym["colorMap"] == [[-300, [255, 204, 50]], [0, [54, 69, 204]]]
    assert sym["opacityMap"] == [[-300, 0], [0, 1]]
