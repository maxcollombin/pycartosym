"""A graphic's transform.orientation and an alignment by expressions."""

import pytest

from pycartosym.converter import Converter
from pycartosym.parser import CartoSymParser


def _json(css: str) -> dict:
    return (
        CartoSymParser()
        .parse_string_to_pydantic(css)
        .to_dict()["stylingRules"][0]["symbolizer"]
    )


@pytest.mark.parametrize("where", ["label", "marker"])
def test_orientation_number_property_and_expression(where):
    for source, expected in (
        ("45", 45),
        ("45 deg", 45),
        ("Rot", {"property": "Rot"}),
        ("Rot * 0.9", {"op": "*", "args": [{"property": "Rot"}, 0.9]}),
    ):
        sym = _json(
            f"L {{ {where}: {{ elements: [ Text {{ text: N, "
            f"transform: {{ orientation: {source} }} }} ] }}; }}"
        )
        assert sym[where]["elements"][0]["transform"]["orientation"] == expected


def test_alignment_from_expressions():
    sym = _json(
        "L { label: { elements: [ Text { text: N, "
        "alignment: {lowerCase(h), v = 'Top' ? 'top' : 'bottom'} } ] }; }"
    )
    h, v = sym["label"]["elements"][0]["alignment"]
    assert h == {"op": "lowerCase", "args": [{"property": "h"}]} and v["op"] == "?:"


def test_round_trip_through_cartosym_css():
    style = {
        "stylingRules": [
            {
                "selector": {"op": "=", "args": [{"sysId": "dataLayer.id"}, "L"]},
                "symbolizer": {
                    "label": {
                        "elements": [
                            {
                                "type": "Text",
                                "text": {"property": "N"},
                                "alignment": [
                                    {"op": "lowerCase", "args": [{"property": "h"}]},
                                    "middle",
                                ],
                                "transform": {"orientation": {"property": "Rot"}},
                            }
                        ]
                    },
                    "marker": {
                        "elements": [
                            {
                                "type": "Image",
                                "image": {"path": "a.svg"},
                                "transform": {"orientation": 45},
                            }
                        ]
                    },
                },
            }
        ]
    }
    css = Converter().csjson_to_cscss(style)
    back = _json(css)
    assert back["label"]["elements"][0]["transform"] == {
        "orientation": {"property": "Rot"}
    }
    assert back["label"]["elements"][0]["alignment"][1] == "middle"
    assert back["marker"]["elements"][0]["transform"] == {"orientation": 45}


def test_sld_label_concatenation_of_properties_and_text():
    from pycartosym import get_codec

    css = (
        "L { label: { elements: [ Text { text: concatenate(Nummer, '.', Teil) } ] }; }"
    )
    style = CartoSymParser().parse_string_to_pydantic(css)
    sld = get_codec("sld").write(style)
    assert (
        "<ogc:PropertyName>Nummer</ogc:PropertyName>.<ogc:PropertyName>Teil</ogc:PropertyName>"
        in sld
    )


@pytest.mark.parametrize("scaling", [[2, 3], {"x": 2, "y": 3}])
def test_scaling_is_written_and_read_back(scaling):
    graphic = {
        "type": "Image",
        "image": {"path": "a.svg"},
        "transform": {"orientation": 45, "scaling": scaling},
    }
    csjson = {"stylingRules": [{"symbolizer": {"marker": {"elements": [graphic]}}}]}
    text = Converter().csjson_to_cscss(csjson)
    assert "transform: {orientation: 45; scaling: 2 3}" in text
    back = Converter().cscss_to_csjson(text)
    transform = back["stylingRules"][0]["symbolizer"]["marker"]["elements"][0]
    assert transform["transform"] == {"orientation": 45, "scaling": [2, 3]}


def test_scaling_is_read_in_a_fill_pattern():
    sym = _json(
        "L { fill: { pattern: Image { image: {path: 'a.svg'}; "
        "transform: { scaling: 2 2 } } }; }"
    )
    assert sym["fill"]["pattern"]["transform"] == {"scaling": [2, 2]}


def _scaling(cscss_scaling):
    from pycartosym import Converter

    cscss = (
        "P { marker: { elements: [ Dot { size: 4 px;"
        f" transform: {{ scaling: {cscss_scaling} }} }} ] }}; }}"
    )
    converter = Converter()
    csjson = converter.cscss_to_csjson(cscss)
    element = csjson["stylingRules"][0]["symbolizer"]["marker"]["elements"][0]
    written = converter.csjson_to_cscss(csjson)
    assert converter.cscss_to_csjson(written) == csjson
    return element["transform"]["scaling"]


def test_transform_scaling_object_with_an_expression():
    assert _scaling("{ x: speed / 10; y: 2 }") == {
        "x": {"op": "/", "args": [{"property": "speed"}, 10]},
        "y": 2,
    }


def test_transform_scaling_array_of_properties_and_expressions():
    assert _scaling("(a, b * 2)") == [
        {"property": "a"},
        {"op": "*", "args": [{"property": "b"}, 2]},
    ]


def test_transform_scaling_tuple_of_numbers():
    assert _scaling("2 3") == [2, 3]
