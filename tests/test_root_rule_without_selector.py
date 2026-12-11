"""A rule without a selector at the root of a style sheet applies to every feature."""

from lxml import etree

from pycartosym.codecs._cascade import absorb_root_rules
from pycartosym.codecs.maplibre import MaplibreWriter
from pycartosym.codecs.sld.writer import SldWriter
from pycartosym.converter import Converter
from pycartosym.models.styles import Style

_SOURCE = """
{ stroke: { width: 2 px; }; }
Roads { [kind = 'a'] { stroke: { color: red; }; } }
"""

_SE = {"se": "http://www.opengis.net/se"}


def _style() -> Style:
    return Style.from_dict(Converter().cscss_to_csjson(_SOURCE))


def test_maplibre_layers_take_the_width_of_the_rule_without_selector():
    layers = MaplibreWriter().write(_style())["layers"]
    assert [layer["paint"] for layer in layers] == [
        {"line-width": 2.0},
        {"line-color": "red", "line-width": 2.0},
    ]


def test_sld_rules_take_the_width_of_the_rule_without_selector():
    root = etree.fromstring(SldWriter().write(_style()).encode("utf-8"))
    rules = root.findall(".//se:Rule", _SE)
    widths = [
        [
            p.text
            for p in r.findall(".//se:SvgParameter", _SE)
            if p.get("name") == "stroke-width"
        ]
        for r in rules
    ]
    assert widths == [["2"], ["2"], ["2"]]


def test_a_rule_that_sets_only_null_is_left_alone():
    rules = [
        {"symbolizer": {"fill": None, "stroke": None}},
        {"selector": {"op": "=", "args": [{"property": "a"}, 1]}},
    ]
    assert absorb_root_rules(rules) is rules


def test_rules_without_any_selector_are_left_alone():
    rules = [{"symbolizer": {"stroke": {"width": {"px": 2.0}}}}]
    assert absorb_root_rules(rules) is rules


def test_a_rule_without_a_selector_after_the_others_overrides_them():
    rules = [
        {
            "selector": {"op": "=", "args": [{"property": "a"}, 1]},
            "symbolizer": {"stroke": {"width": {"px": 5.0}, "color": "red"}},
            "nestedRules": [
                {
                    "selector": {"op": "=", "args": [{"property": "b"}, 1]},
                    "symbolizer": {"stroke": {"width": {"px": 6.0}}},
                }
            ],
        },
        {"symbolizer": {"stroke": {"width": {"px": 2.0}}}},
    ]
    (rule,) = absorb_root_rules(rules)
    assert rule["symbolizer"]["stroke"] == {"width": {"px": 2.0}, "color": "red"}
    assert rule["nestedRules"][0]["symbolizer"]["stroke"] == {"width": {"px": 2.0}}


def test_a_null_after_the_other_rules_unsets_what_they_set():
    rules = [
        {
            "selector": {"op": "=", "args": [{"property": "a"}, 1]},
            "symbolizer": {"fill": {"color": "red"}, "stroke": {"color": "blue"}},
        },
        {"symbolizer": {"fill": None}},
    ]
    (rule,) = absorb_root_rules(rules)
    assert rule["symbolizer"] == {"fill": None, "stroke": {"color": "blue"}}
