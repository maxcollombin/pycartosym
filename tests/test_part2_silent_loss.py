"""Part 2 constructs that were lost without a warning (#282, #283, #284, #285)."""

from __future__ import annotations

import logging

import pytest

from pycartosym import Converter
from pycartosym.codecs import get_codec
from pycartosym.parser import CartoSymParser


def _round_trip(cscss: str) -> dict:
    c = Converter()
    first = c.cscss_to_csjson(cscss)
    assert c.cscss_to_csjson(c.csjson_to_cscss(first)) == first
    return first


def _element(csjson: dict) -> dict:
    return csjson["stylingRules"][0]["symbolizer"]["marker"]["elements"][0]


class TestUnsupportedMembersAreReported:
    def test_fill_gradient(self, caplog):
        with caplog.at_level(logging.WARNING):
            style = CartoSymParser().parse_string_to_pydantic(
                "L { fill: { gradient: { type: linear } }; stroke: { color: red }; }"
            )
        assert "fill.gradient: not supported, ignored" in caplog.text
        assert style.to_dict()["stylingRules"][0]["symbolizer"]["stroke"]

    def test_unknown_stroke_member(self, caplog):
        with caplog.at_level(logging.WARNING):
            CartoSymParser().parse_string_to_pydantic(
                "L { stroke: { color: red; wobble: 2 }; }"
            )
        assert "stroke.wobble: not supported, ignored" in caplog.text

    def test_known_members_do_not_warn(self, caplog):
        with caplog.at_level(logging.WARNING):
            CartoSymParser().parse_string_to_pydantic(
                "L { fill: { color: red; opacity: 0.5 }; "
                "stroke: { color: red; width: 2; cap: round; dashPattern: 5 5 }; }"
            )
        assert "not supported" not in caplog.text


class TestTranslation:
    CSCSS = "L { marker: { elements: [ Circle { radius: 3; %s } ] }; }"

    def test_read_as_a_point(self):
        el = _element(_round_trip(self.CSCSS % "transform: { translation: 2 3 }"))
        assert el["transform"] == {"translation": {"x": 2, "y": 3}}

    def test_with_units(self):
        el = _element(_round_trip(self.CSCSS % "transform: { translation: 2 px 3 px }"))
        assert el["transform"]["translation"] == {"x": {"px": 2}, "y": {"px": 3}}

    def test_sld_displacement(self):
        style = CartoSymParser().parse_string_to_pydantic(
            self.CSCSS % "transform: { translation: 2 3 }"
        )
        xml = get_codec("sld").write(style)
        assert "<se:DisplacementX>2</se:DisplacementX>" in xml
        assert "<se:DisplacementY>-3</se:DisplacementY>" in xml

    def test_sld_adds_position_and_translation(self):
        style = CartoSymParser().parse_string_to_pydantic(
            self.CSCSS % "position: 1 1; transform: { translation: 2 3 }"
        )
        xml = get_codec("sld").write(style)
        assert "<se:DisplacementX>3</se:DisplacementX>" in xml


class TestNestedGraphics:
    def test_multi_graphic_in_a_multi_graphic(self):
        el = _element(
            _round_trip(
                "L { marker: { elements: [ Graphic { elements: "
                "[ Circle { radius: 3; position: 2 3 }, Dot { size: 2 } ] } ] }; }"
            )
        )
        assert [e["type"] for e in el["elements"]] == ["Circle", "Dot"]
        assert el["elements"][0]["position"] == {"x": 2.0, "y": 3.0}

    def test_graphic_instance(self):
        el = _element(
            _round_trip(
                "L { marker: { elements: "
                "[ GraphicInstance { element: Circle { radius: 4 } } ] }; }"
            )
        )
        assert el["element"] == {"type": "Circle", "radius": 4}


class TestImageOutline:
    CSCSS = (
        "L { marker: { elements: [ Image { image: { uri: 'a.svg' }; "
        "outline: { size: 2; color: black } } ] }; }"
    )

    def test_size_is_a_number(self):
        el = _element(_round_trip(self.CSCSS))
        assert el["outline"] == {"size": 2, "color": "black"}

    @pytest.mark.parametrize("fmt", ["sld", "maplibre"])
    def test_writers_refuse_it(self, fmt):
        style = CartoSymParser().parse_string_to_pydantic(self.CSCSS)
        with pytest.raises(NotImplementedError, match="outline"):
            get_codec(fmt).write(style)
