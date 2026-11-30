"""colorMap / opacityMap entries with a name for the legend (#310)."""

from __future__ import annotations

import pytest

from pycartosym.converter import Converter
from pycartosym.parser import CartoSymParser


def _symbolizer(css: str) -> dict:
    style = CartoSymParser().parse_string_to_pydantic(css)
    return style.to_dict()["stylingRules"][0]["symbolizer"]


def test_an_instance_entry_reads_its_name():
    sym = _symbolizer(
        "E { singleChannel: e; "
        "colorMap: [ {0, #FFFFB2, 'low'}, {4, #BD0026, 'l''haut'}, 8 255 0 0 ]; "
        "opacityMap: [ {0, 0.5, 'bas'}, 10 1 ]; }"
    )
    assert sym["colorMap"] == [
        [0, "#FFFFB2", "low"],
        [4, "#BD0026", "l'haut"],
        [8, [255, 0, 0]],
    ]
    assert sym["opacityMap"] == [[0, 0.5, "bas"], [10, 1]]


@pytest.mark.parametrize(
    "css",
    [
        "E { colorMap: [ {0, #FFFFB2, 'low'}, 4 #BD0026 ]; "
        "opacityMap: [ {0, 0.5, 'a'} ]; }",
        "E { hillShading: { factor: 2; "
        "colorMap: [ {0, #000000, 'ombre'}, 1 #FFFFFF ] }; }",
    ],
)
def test_names_round_trip(css):
    style = CartoSymParser().parse_string_to_pydantic(css)
    written = Converter().style_to_cscss(style)
    assert CartoSymParser().parse_string_to_pydantic(written) == style


def test_a_named_entry_is_written_as_an_instance():
    style = CartoSymParser().parse_string_to_pydantic(
        "E { colorMap: [ {0, 255 255 178, 'low'} ]; }"
    )
    assert "colorMap: [{0.0, #ffffb2, 'low'}]" in Converter().style_to_cscss(style)


@pytest.mark.parametrize(
    "entries",
    ["[ {0, #FFF, low} ]", "[ {0} ]", "[ {0, #FFF, 'a', 'b'} ]", "[ x #FFF ]"],
)
def test_an_unreadable_entry_raises(entries):
    with pytest.raises(ValueError, match="colorMap: cannot read the entry"):
        _symbolizer(f"E {{ colorMap: {entries}; }}")
