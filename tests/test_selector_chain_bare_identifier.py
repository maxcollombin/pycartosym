"""A bare boolean identifier in a chain of selectors is kept (#305)."""

from __future__ import annotations

import pytest

from pycartosym.converter import Converter
from pycartosym.parser import CartoSymParser

CLASS_PATH = {"op": "=", "args": [{"property": "class"}, "path"]}
MARKED = {"property": "marked"}
LAYER_R = {"op": "=", "args": [{"sysId": "dataLayer.id"}, "R"]}


def _selector(css: str, nested: bool = False) -> object:
    rule = Converter().cscss_to_csjson(css)["stylingRules"][0]
    return rule["nestedRules"][0]["selector"] if nested else rule["selector"]


@pytest.mark.parametrize(
    "css, expected",
    [
        ("[class = 'path'][marked] { opacity: 1; }", [CLASS_PATH, MARKED]),
        ("[marked][class = 'path'] { opacity: 1; }", [MARKED, CLASS_PATH]),
        ("R[a][b] { opacity: 1; }", [LAYER_R, {"property": "a"}, {"property": "b"}]),
    ],
)
def test_bare_identifier_kept_in_chain(css, expected):
    assert _selector(css) == {"op": "and", "args": expected}


def test_nested_rule_chain():
    css = "Roads { [class = 'path'][marked] { stroke: { width: 1 px; }; } }"
    assert _selector(css, nested=True) == {"op": "and", "args": [CLASS_PATH, MARKED]}


def test_chain_round_trips():
    style = CartoSymParser().parse_string_to_pydantic(
        "[class = 'path'][marked] { opacity: 1; }"
    )
    written = Converter().style_to_cscss(style)
    assert CartoSymParser().parse_string_to_pydantic(written) == style
