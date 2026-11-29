"""A coverage drawn with the default rendering (#298)."""

from __future__ import annotations

from pathlib import Path

from pycartosym.codecs import get_codec
from pycartosym.parser import CartoSymParser

ROOT = Path(__file__).resolve().parent.parent
RASTER = ROOT / "tests/fixtures/geoserver-sld/raster.sld"


def test_opacity_only_raster_reads_as_a_coverage_rule():
    style = get_codec("sld:geoserver").read(RASTER)
    rule = style.to_dict()["stylingRules"][0]
    assert rule["selector"] == {
        "op": "=",
        "args": [{"sysId": "dataLayer.type"}, "coverage"],
    }
    assert rule["symbolizer"] == {"opacity": 1.0}


def test_it_round_trips():
    codec = get_codec("sld:geoserver")
    style = codec.read(RASTER)
    xml = codec.write(style)
    assert "<RasterSymbolizer>" in xml and "<Opacity>1</Opacity>" in xml
    assert codec.read(xml) == style


def test_a_coverage_rule_from_cartosym_css():
    style = CartoSymParser().parse_string_to_pydantic(
        "[dataLayer.type = coverage] { opacity: 0.5; }"
    )
    xml = get_codec("sld").write(style)
    assert "<se:CoverageStyle>" in xml
    assert "<se:RasterSymbolizer>" in xml
    assert "<se:Opacity>0.5</se:Opacity>" in xml


def test_a_raster_with_channels_gets_no_selector():
    style = CartoSymParser().parse_string_to_pydantic("L { singleChannel: band1; }")
    xml = get_codec("sld:1.0.0").write(style)
    rule = get_codec("sld:1.0.0").read(xml).to_dict()["stylingRules"][0]
    assert "dataLayer.type" not in str(rule.get("selector"))


def test_a_vector_rule_with_only_opacity_is_still_dropped(caplog):
    style = CartoSymParser().parse_string_to_pydantic(
        "[dataLayer.type = coverage] { opacity: 0.5; } L { opacity: 0.3; }"
    )
    xml = get_codec("sld").write(style)
    assert xml.count("<se:Rule>") == 1
    assert "dropping symbolizer-less rule" in caplog.text
