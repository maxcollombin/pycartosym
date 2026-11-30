"""A variable holding a whole stroke or fill (#307)."""

from __future__ import annotations

import json
import logging
from pathlib import Path

from jsonschema import validate

from pycartosym.codecs import get_codec
from pycartosym.converter import Converter
from pycartosym.models.styles import Style
from pycartosym.parser import CartoSymParser

SCHEMA = (
    Path(__file__).resolve().parent.parent
    / "src/pycartosym/schemas/CartoSym-JSON.schema.json"
)
CSS = """@farbeUmriss = #232323;
@umriss = { color: #232323; width: 0.2 m; join: miter; cap: butt };
@f = { color: #ff0000; opacity: 0.5 };
@u2 = { color: @farbeUmriss; width: 0.2 m };
[ebene >= 0] { stroke: @umriss; fill: @f; }
[ebene < 0] { stroke: @u2; }
"""


def _ref(name: str) -> dict:
    return {"$ref": f"#/$variables/{name}"}


def test_read_from_cartosym_css():
    data = Converter().cscss_to_csjson(CSS)
    assert data["$variables"]["umriss"] == {
        "color": [35, 35, 35],
        "width": {"m": 0.2},
        "cap": "butt",
        "join": "miter",
    }
    assert data["$variables"]["f"] == {"color": [255, 0, 0], "opacity": 0.5}
    # a variable built from another one keeps the reference
    assert data["$variables"]["u2"]["color"] == _ref("farbeUmriss")
    first, second = (rule["symbolizer"] for rule in data["stylingRules"])
    assert first == {"fill": _ref("f"), "stroke": _ref("umriss")}
    assert second == {"stroke": _ref("u2")}
    validate(data, json.loads(SCHEMA.read_text(encoding="utf-8")))


def test_cartosym_css_round_trips():
    style = CartoSymParser().parse_string_to_pydantic(CSS)
    written = Converter().style_to_cscss(style)
    assert "stroke: @umriss;" in written and "fill: @f;" in written
    assert CartoSymParser().parse_string_to_pydantic(written) == style


def test_cartosym_json_reads_and_writes():
    data = {
        "$variables": {
            "umriss": {"color": "#232323", "width": {"m": 0.2}, "join": "miter"}
        },
        "stylingRules": [{"symbolizer": {"stroke": _ref("umriss")}}],
    }
    css = Converter().csjson_to_cscss(data)
    assert "@umriss = {color: #232323; width: 0.2 m; join: miter};" in css
    assert "stroke: @umriss;" in css


def test_sld_resolves_the_variable():
    style = Style.model_validate(
        {
            "$variables": {"umriss": {"color": [35, 35, 35], "width": 2}},
            "stylingRules": [{"symbolizer": {"stroke": _ref("umriss")}}],
        }
    )
    xml = get_codec("sld").write(style)
    assert "#232323" in xml and "<se:LineSymbolizer>" in xml


def test_other_instances_stay_text(caplog):
    with caplog.at_level(logging.WARNING):
        data = Converter().cscss_to_csjson(
            "@sym = { size: 3; shape: circle };\nR { opacity: 1; }"
        )
    assert isinstance(data["$variables"]["sym"], str)
    assert "kept as text" in caplog.text
