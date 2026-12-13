"""Variable controls, in both encodings."""

from __future__ import annotations

import json
from pathlib import Path

import pytest
from jsonschema import Draft202012Validator

import pycartosym
from pycartosym.converter import Converter
from pycartosym.models.styles import Style

_CSS = """
@w = 2;
@c = #E6A082;
@w { title: 'Width of the ''bands'''; description: 'In m'; minimum: 0.5;
     maximum: 5; step: 0.5; override: user };
@c { title: 'Areas';
     options: [ { value: #E6A082; title: 'Standard' }, { value: #C0504D } ] };
[a = 1] { stroke: { width: @w; color: @c; }; }
"""

_SCHEMA = Path(pycartosym.__file__).parent / "schemas" / "CartoSym-JSON.schema.json"


def test_controls_are_read_and_written_back():
    """CartoSym-CSS to CartoSym-JSON and back, valid against the schema."""
    converter = Converter()
    data = converter.cscss_to_csjson(_CSS)
    width = data["$variableControls"]["w"]
    assert width["title"] == "Width of the 'bands'"
    assert (width["minimum"], width["maximum"], width["step"]) == (0.5, 5, 0.5)
    assert width["override"] == "user"
    options = data["$variableControls"]["c"]["options"]
    assert options[0] == {"value": data["$variables"]["c"], "title": "Standard"}
    assert "title" not in options[1]
    # the members of a control are not properties of the next rule
    assert set(data["stylingRules"][0]["symbolizer"]) == {"stroke"}
    Draft202012Validator(json.loads(_SCHEMA.read_text("utf-8"))).validate(data)

    again = converter.cscss_to_csjson(converter.csjson_to_cscss(data))
    assert again == data


def test_a_control_does_not_set_the_value():
    """A control alone defines no variable, and portrayal drops it."""
    data = Converter().cscss_to_csjson("@w { minimum: 1 };")
    assert "$variables" not in data
    style = Style.from_dict(Converter().cscss_to_csjson(_CSS))
    assert style.resolve_variables().variable_controls is None


def test_an_unknown_member_is_rejected():
    """A misspelt member is an error, not dropped."""
    with pytest.raises(ValueError, match="minimun"):
        Converter().cscss_to_csjson("@w { minimun: 1 };")


def test_inlined_includes_merge_controls(tmp_path):
    """A later control for a variable replaces the earlier one."""
    (tmp_path / "base.cscss").write_text(
        "@w = 2;\n@w { title: 'Base' };\n@v { title: 'Kept' };\n"
    )
    theme = tmp_path / "theme.cscss"
    theme.write_text(".include 'base.cscss'\n@w { title: 'Theme' };\n")
    style = Converter(inline_includes=True).parser.parse_file_to_pydantic(theme)
    assert {k: c.title for k, c in style.variable_controls.items()} == {
        "w": "Theme",
        "v": "Kept",
    }


def test_a_value_with_a_unit_is_written_back():
    """``3 px``, as a value or an option, keeps its CartoSym-CSS form."""
    css = "@w = 3 px; @w { options: [ { value: 1 px } ] };"
    converter = Converter()
    data = converter.cscss_to_csjson(css)
    assert converter.cscss_to_csjson(converter.csjson_to_cscss(data)) == data
