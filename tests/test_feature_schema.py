"""A feature schema bounds a pass computed from a property."""

from __future__ import annotations

import json

import pytest

from pycartosym.cli import main
from pycartosym.codecs import get_codec
from pycartosym.codecs._schema import property_domains
from pycartosym.converter import Converter

_CSS = """
Roads { stroke: { color: black; width: 3 px; }; [viz.pass = level + 1] {
  stroke: { color: white; width: 1 px; }; } }
"""
_SCHEMA = {
    "type": "object",
    "properties": {"level": {"type": "integer", "minimum": 0, "maximum": 2}},
}


def _style():
    return Converter().parser.parse_string_to_pydantic(_CSS)


@pytest.mark.parametrize(
    ("definition", "values"),
    [
        ({"type": "integer", "minimum": 0, "maximum": 2}, [0, 1, 2]),
        ({"type": ["integer", "null"], "exclusiveMinimum": 0, "maximum": 2}, [1, 2]),
        ({"enum": [3, 1, None]}, [3, 1]),
        ({"const": 4}, [4]),
        ({"type": "integer", "minimum": 0}, None),
        ({"type": "number", "minimum": 0, "maximum": 2}, None),
        ({"type": "integer", "minimum": 0, "maximum": 1000}, None),
        ({"enum": ["a", "b"]}, None),
    ],
)
def test_property_domains(definition, values):
    assert property_domains({"properties": {"p": definition}}).get("p") == values


def test_a_schema_without_properties_is_an_error():
    with pytest.raises(ValueError, match="properties"):
        property_domains({"type": "object"})


def test_maplibre_draws_one_layer_for_each_pass():
    """The layers of a pass come after those of the one before."""
    layers = get_codec("maplibre").writer.write(_style(), schema=_SCHEMA)["layers"]
    text = [json.dumps(layer.get("filter")) for layer in layers]
    levels = [f for f in text if '"level"' in f]
    assert [f'["get", "level"], {n}]' in f for n, f in enumerate(levels)] == [True] * 3


def test_sld_has_one_feature_type_style_for_each_pass():
    xml = get_codec("sld").writer.write(_style(), schema=_SCHEMA)
    assert xml.count("<se:FeatureTypeStyle") == 4


@pytest.mark.parametrize("target", ["maplibre", "sld"])
def test_without_bounds_the_pass_is_refused(target):
    writer = get_codec(target).writer
    for schema in (None, {"properties": {"level": {"type": "integer"}}}):
        with pytest.raises(NotImplementedError):
            writer.write(_style(), schema=schema)


def test_cli_schema(tmp_path, capsys):
    source = tmp_path / "s.cscss"
    source.write_text(_CSS)
    schema = tmp_path / "schema.json"
    schema.write_text(json.dumps(_SCHEMA))
    assert main([str(source), "-t", "maplibre", "--schema", str(schema)]) == 0
    assert '"level"' in capsys.readouterr().out
    assert main([str(source), "-t", "csjson", "--schema", str(schema)]) != 0
