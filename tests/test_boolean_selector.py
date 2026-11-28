"""A boolean `selector`: `true` selects everything, `false` nothing."""

from pycartosym.codecs.maplibre.writer import MaplibreWriter
from pycartosym.codecs.sld.writer import SldWriter
from pycartosym.converter import Converter
from pycartosym.models.styles import Style


def _style(selector):
    return Style.from_dict(
        {
            "stylingRules": [
                {
                    "name": "a",
                    "selector": selector,
                    "symbolizer": {"fill": {"color": "red"}},
                }
            ]
        }
    )


def test_csjson_boolean_selector_is_read_and_kept():
    dumped = _style(True).model_dump(by_alias=True, exclude_none=True)
    assert dumped["stylingRules"][0]["selector"] is True


def test_boolean_selector_round_trips_through_cscss():
    converter = Converter()
    cscss = converter.style_to_cscss(_style(True))
    assert "[true]" in cscss
    back = converter.cscss_to_csjson(cscss)
    assert back["stylingRules"][0]["selector"] is True


def test_true_selector_has_no_filter_in_sld_and_maplibre():
    assert "Filter" not in SldWriter().write(_style(True))
    layer = MaplibreWriter().write(_style(True))["layers"][0]
    assert "filter" not in layer


def test_false_selector_rule_is_not_written():
    style = Style.from_dict(
        {
            "stylingRules": [
                {
                    "name": "never",
                    "selector": False,
                    "symbolizer": {"fill": {"color": "red"}},
                },
                {"name": "always", "symbolizer": {"fill": {"color": "blue"}}},
            ]
        }
    )
    sld = SldWriter().write(style)
    assert "#0000ff" in sld and "#ff0000" not in sld
    layers = MaplibreWriter().write(style)["layers"]
    assert [layer["id"] for layer in layers] == ["always"]


# A boolean property as a selector (`[visible]`)


def _selectors(cscss):
    rule = Converter().cscss_to_csjson(cscss)["stylingRules"][0]
    return rule.get("selector"), [
        n.get("selector") for n in rule.get("nestedRules", [])
    ]


def test_bare_property_selector_is_kept():
    top, _ = _selectors("[visible] { opacity: 0.5; }")
    assert top == {"property": "visible"}


def test_bare_property_selector_of_a_nested_rule_is_kept():
    _, nested = _selectors("L { [visible] { fill.color: red; } }")
    assert nested == [{"property": "visible"}]


def test_name_starting_like_a_system_identifier_is_a_property():
    for name in ("visible", "visitors", "vizier", "dataLayerName", "capabilitiesX"):
        top, _ = _selectors(f"[{name} = 1] {{ opacity: 0.5; }}")
        assert top["args"][0] == {"property": name}
    for name in ("viz.sd", "visualization.dateTime", "dataLayer.type"):
        top, _ = _selectors(f"[{name} = 1] {{ opacity: 0.5; }}")
        assert top["args"][0] == {"sysId": name}


def test_bare_property_selector_is_written_as_equal_to_true():
    style = _style({"property": "visible"})
    sld = SldWriter().write(style)
    assert "<ogc:PropertyName>visible</ogc:PropertyName>" in sld
    assert "<ogc:Literal>true</ogc:Literal>" in sld
    layers = MaplibreWriter().write(style)["layers"]
    assert layers[0]["filter"] == ["==", ["get", "visible"], True]
