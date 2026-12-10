"""Comments inside an array or a nested object of CartoSym-CSS are skipped."""

from __future__ import annotations

import pytest

from pycartosym.converter import Converter

_COLOR_MAP = [[0.0, "red"], [1.0, "blue"]]


def _symbolizer(source: str) -> dict:
    return Converter().cscss_to_csjson(source)["stylingRules"][0]["symbolizer"]


@pytest.mark.parametrize(
    "source",
    [
        "L { colorMap: [ 0 red, /* c */ 1 blue ]; }",
        "L { colorMap: [ 0 red, // c\n 1 blue ]; }",
        "L { colorMap: [ 0 red, 1 blue /* c */ ]; }",
        "L { colorMap: [ 0 red, // the river\n 1 blue // the sea\n ]; }",
    ],
)
def test_a_comment_inside_a_color_map_is_skipped(source):
    assert _symbolizer(source) == {"colorMap": _COLOR_MAP}


def test_a_comment_inside_a_nested_object_keeps_the_next_member():
    source = "L { stroke: { width: 2 px; /* c */ color: red }; }"
    assert _symbolizer(source) == {"stroke": {"width": {"px": 2.0}, "color": "red"}}


def test_comment_markers_inside_a_string_are_kept():
    source = "L { label: { elements: [ Text { text: 'http://a /* b */' } ] }; }"
    text = _symbolizer(source)["label"]["elements"][0]["text"]
    assert text == "http://a /* b */"
