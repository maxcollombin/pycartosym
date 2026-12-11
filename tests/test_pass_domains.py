"""A pass that depends on a property is known from the values the property takes."""

from __future__ import annotations

import json

import pytest

from pycartosym.codecs._cascade import flatten_cascade_rules
from pycartosym.codecs.maplibre import MaplibreWriter
from pycartosym.converter import Converter
from pycartosym.models.styles import Style

_SOURCE = """
{ fill: null; stroke: null; marker: null; }
Roads
{
   stroke: { color: gray; width: 1 px; };
   [viz.pass = 2 * level + 1] { stroke: { color: red; }; }
}
"""


def _style() -> Style:
    return Style.from_dict(Converter().cscss_to_csjson(_SOURCE))


def test_a_pass_that_depends_on_a_property_is_known_from_its_values():
    rules = [rule.to_dict() for rule in _style().styling_rules]
    nodes = [
        node
        for node in flatten_cascade_rules(rules, domains={"level": [0, 1]})
        if (node.get("symbolizer") or {}).get("stroke")
    ]
    reds = [
        json.dumps(node["selector"])
        for node in nodes
        if node["symbolizer"]["stroke"]["color"] == "red"
    ]
    assert len(nodes) == 3  # gray in pass 0, red in pass 1 and in pass 3
    assert '{"sysId": "viz.pass"}, 1]' in reds[0] and '"level"}, 0]' in reds[0]
    assert '{"sysId": "viz.pass"}, 3]' in reds[1] and '"level"}, 1]' in reds[1]


def test_a_pass_that_depends_on_a_property_needs_its_values():
    with pytest.raises(NotImplementedError):
        MaplibreWriter().write(_style())
