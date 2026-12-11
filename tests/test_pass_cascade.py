"""A later pass resolves its Symbolizer from every rule selecting the feature.

What a pass decides is only whether the feature is drawn: in pass 0 every
feature a rule selects is drawn, in a later pass only the features that a rule
testing ``viz.pass`` selects. A property set by a rule that does not test the
pass (here the stroke width) still applies in that later pass.
"""

from lxml import etree

from pycartosym.codecs.maplibre import MaplibreWriter
from pycartosym.codecs.sld.writer import SldWriter
from pycartosym.converter import Converter
from pycartosym.models.styles import Style

_SOURCE = """
{ fill: null; stroke: null; marker: null; }
Roads
{
   stroke: { color: gray; width: 3 px; };
   [kind = 'a'] { [viz.pass = 1] { stroke: { color: red; }; } }
}
"""

_SE = {"se": "http://www.opengis.net/se", "ogc": "http://www.opengis.net/ogc"}


def _style() -> Style:
    return Style.from_dict(Converter().cscss_to_csjson(_SOURCE))


def test_maplibre_pass_one_inherits_the_width_and_selects_only_its_features():
    layers = MaplibreWriter().write(_style())["layers"]
    paint = [layer["paint"] for layer in layers]
    assert paint[-1] == {"line-color": "red", "line-width": 3.0}
    assert layers[-1]["filter"] == ["==", ["get", "kind"], "a"]


def test_sld_pass_one_inherits_the_width_and_selects_only_its_features():
    root = etree.fromstring(SldWriter().write(_style()).encode("utf-8"))
    pass_one = root.findall(".//se:FeatureTypeStyle", _SE)[-1]
    params = {
        p.get("name"): p.text for p in pass_one.findall(".//se:SvgParameter", _SE)
    }
    assert params == {"stroke": "#ff0000", "stroke-width": "3"}
    assert pass_one.findall(".//ogc:Literal", _SE)[0].text == "a"


_SIBLING = """
{ fill: null; stroke: null; marker: null; }
Roads
{
   [kind = 'a'] { stroke: { width: 3 px; }; }
   [viz.pass = 1] { stroke: { color: red; }; }
}
"""


def _sibling_style() -> Style:
    return Style.from_dict(Converter().cscss_to_csjson(_SIBLING))


def test_maplibre_pass_one_takes_the_sibling_rule_that_selects_the_same_features():
    layers = MaplibreWriter().write(_sibling_style())["layers"]
    pass_one = [layer for layer in layers if "line-color" in layer["paint"]]
    by_filter = {str(layer.get("filter")): layer["paint"] for layer in pass_one}
    assert by_filter["['==', ['get', 'kind'], 'a']"] == {
        "line-color": "red",
        "line-width": 3.0,
    }
    assert by_filter["['!', ['==', ['get', 'kind'], 'a']]"] == {"line-color": "red"}


def test_sld_pass_one_takes_the_sibling_rule_that_selects_the_same_features():
    root = etree.fromstring(SldWriter().write(_sibling_style()).encode("utf-8"))
    widths = [
        p.text
        for rule in root.findall(".//se:Rule", _SE)
        for p in rule.findall(".//se:SvgParameter", _SE)
        if p.get("name") == "stroke-width"
        and rule.find(".//se:SvgParameter[@name='stroke']", _SE) is not None
    ]
    assert widths == ["3"]


_NESTED = """
{ fill: null; stroke: null; marker: null; }
Roads
{
   [kind = 'a'] { stroke: { width: 3 px; }; [big = 1] { stroke: { opacity: 0.5; }; } }
   [lit = 1] { stroke: { width: 7 px; }; }
   [viz.pass = 1] { stroke: { color: red; }; }
}
"""


def test_maplibre_pass_one_combines_overlapping_and_nested_sibling_rules():
    style = Style.from_dict(Converter().cscss_to_csjson(_NESTED))
    layers = MaplibreWriter().write(style)["layers"]
    pass_one = [layer for layer in layers if "line-color" in layer["paint"]]
    paints = sorted(
        (layer["paint"]["line-width"] if "line-width" in layer["paint"] else 0.0)
        + layer["paint"].get("line-opacity", 0.0)
        for layer in pass_one
    )
    # none: no width; kind a: 3; kind a and big: 3 + opacity; lit: 7;
    # kind a and lit: 7 (the later rule wins); all three: 7 + opacity
    assert paints == [0.0, 3.0, 3.5, 7.0, 7.0, 7.5]


def test_maplibre_pass_one_combines_more_than_eight_overlapping_rules():
    rules = "\n".join(
        f"   [p{i} = 1] {{ stroke: {{ width: {i + 1} px; }}; }}" for i in range(12)
    )
    source = (
        "{ fill: null; stroke: null; marker: null; }\n"
        f"Roads {{\n{rules}\n   [viz.pass = 1] {{ stroke: {{ color: red; }}; }}\n}}"
    )
    style = Style.from_dict(Converter().cscss_to_csjson(source))
    layers = MaplibreWriter().write(style)["layers"]
    red = [layer for layer in layers if "line-color" in layer["paint"]]
    # the last rule that applies gives the width: 12 widths, and none
    assert sorted(layer["paint"].get("line-width", 0.0) for layer in red) == [
        0.0,
        *map(float, range(1, 13)),
    ]


_TWO_BLOCKS = """
{ fill: null; stroke: null; marker: null; }
Roads { [kind = 'a'] { stroke: { width: 3 px; }; } }
Roads { [viz.pass = 1] { stroke: { color: red; }; } }
"""


def test_a_pass_rule_takes_the_rules_of_another_block_of_the_same_layer():
    style = Style.from_dict(Converter().cscss_to_csjson(_TWO_BLOCKS))
    layers = MaplibreWriter().write(style)["layers"]
    assert [lyr["paint"] for lyr in layers[-2:]] == [
        {"line-color": "red", "line-width": 3.0},
        {"line-color": "red"},
    ]
    root = etree.fromstring(SldWriter().write(style).encode("utf-8"))
    widths = [
        p.text
        for p in root.findall(".//se:SvgParameter", _SE)
        if p.get("name") == "stroke-width"
    ]
    assert widths == ["3", "3"]


_OVERLAPPING = """
{ fill: null; stroke: null; marker: null; }
Roads
{
   fill: { color: blue; };
   stroke: { color: gray; width: 1 px; };
   [size > 1] { fill: { color: green; }; }
   [kind = 'a'] { stroke: { color: red; }; }
}
"""


def test_maplibre_two_refinements_that_overlap_are_resolved_together():
    style = Style.from_dict(Converter().cscss_to_csjson(_OVERLAPPING))
    layers = MaplibreWriter().write(style)["layers"]
    both = [
        layer["paint"]
        for layer in layers
        if layer["filter"]
        == ["all", [">", ["get", "size"], 1], ["==", ["get", "kind"], "a"]]
    ]
    assert both == [
        {"fill-color": "green"},
        {"line-color": "red", "line-width": 1.0},
    ]


_SAME_PASS = """
{ fill: null; stroke: null; marker: null; }
Roads
{
   stroke: { color: gray; width: 1 px; };
   [viz.pass = 1 and kind = 'a'] { stroke: { color: red; }; }
   [viz.pass = 1 and size > 1] { stroke: { width: 5 px; }; }
}
"""


def test_maplibre_two_rules_that_test_the_same_pass_are_resolved_together():
    style = Style.from_dict(Converter().cscss_to_csjson(_SAME_PASS))
    layers = MaplibreWriter().write(style)["layers"]
    # one layer per drawing: no feature is drawn by two of them
    both = [
        layer["paint"]
        for layer in layers
        if ["==", ["get", "kind"], "a"] in layer.get("filter", [])
        and [">", ["get", "size"], 1] in layer.get("filter", [])
    ]
    assert both == [{"line-color": "red", "line-width": 5.0}]


def test_a_pass_inside_a_rule_that_tests_another_pass_is_written():
    source = """
{ fill: null; stroke: null; marker: null; }
Roads
{
   [viz.pass = 1]
   {
      stroke: { color: red; };
      [viz.pass = 2] { stroke: { width: 4 px; }; }
   }
}
"""
    style = Style.from_dict(Converter().cscss_to_csjson(source))
    paints = [layer["paint"] for layer in MaplibreWriter().write(style)["layers"]]
    assert paints == [{"line-color": "red"}]


_SCALES = """
{ fill: null; stroke: null; marker: null; }
Roads
{
   stroke: { color: gray; width: 1 px; };
   [viz.sd < 10000] { stroke: { width: 3 px; }; }
   [kind = 'a'] { stroke: { color: red; }; }
}
"""


def test_maplibre_scale_ranges_are_resolved_with_the_rules_that_overlap():
    style = Style.from_dict(Converter().cscss_to_csjson(_SCALES))
    layers = MaplibreWriter().write(style)["layers"]
    drawn = {
        (
            layer.get("maxzoom") is not None or layer.get("minzoom") is not None,
            layer["paint"]["line-color"],
            layer["paint"]["line-width"],
        )
        for layer in layers
        if ["==", ["get", "kind"], "a"] in layer.get("filter", [])
    }
    # kind = 'a' is red at every scale, 3 px wide where the scale rule applies
    assert {color for _, color, _ in drawn} == {"red"}
    assert {width for _, _, width in drawn} == {1.0, 3.0}
