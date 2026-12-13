"""Variables as the specification defines them: by name, merged, without cycles."""

from __future__ import annotations

import logging

import pytest

from pycartosym.converter import Converter
from pycartosym.models.styles import Style


def _style(variables, width=None):
    stroke = {"width": {"px": width or {"variable": "w"}}}
    return {
        "$variables": variables,
        "stylingRules": [{"symbolizer": {"stroke": stroke}}],
    }


def test_former_pointer_is_read_with_a_warning(caplog):
    """``$ref`` to a variable, also one of another file, becomes its name."""
    data = _style({"w": 2}, {"$ref": "base.cs.json#/$variables/w"})
    with caplog.at_level(logging.WARNING):
        style = Style.from_dict(data)
    width = style.to_dict()["stylingRules"][0]["symbolizer"]["stroke"]["width"]
    assert width["value"] == {"variable": "w"}
    assert "$ref" in caplog.text


@pytest.mark.parametrize(
    "variables",
    [
        {"w": {"variable": "w"}},
        {"w": {"variable": "v"}, "v": {"op": "*", "args": [{"variable": "w"}, 2]}},
    ],
)
def test_a_variable_cycle_is_an_error(variables):
    """A value that references itself makes the style sheet invalid."""
    with pytest.raises(ValueError, match="reference themselves"):
        Style.from_dict(_style(variables))


def test_a_cycle_in_cartosym_css_is_an_error():
    """The same in CartoSym-CSS."""
    css = "@a = @b; @b = @a; [a = 1] { stroke: { width: @a }; }"
    with pytest.raises(ValueError, match="reference themselves"):
        Converter().cscss_to_csjson(css)


def test_a_property_expression_stays_an_expression():
    """A variable reading a feature property is not folded to a constant."""
    expr = {"op": "*", "args": [{"property": "lanes"}, 3]}
    resolved = Style.from_dict(_style({"w": expr})).resolve_variables().to_dict()
    assert resolved["stylingRules"][0]["symbolizer"]["stroke"]["width"]["value"] == expr


def test_inlined_includes_merge_metadata_and_variables(tmp_path):
    """The value set last wins; a property with several values keeps all."""
    (tmp_path / "base.cscss").write_text(
        ".title 'Base'\n.description 'From the base'\n.keyword 'roads'\n"
        "@w = 2;\n[a = 1] { stroke: { width: @w }; }\n"
    )
    theme = tmp_path / "theme.cscss"
    theme.write_text(
        ".title 'Theme'\n.keyword 'dark'\n.include 'base.cscss'\n@w = 3;\n"
    )
    style = Converter(inline_includes=True).parser.parse_file_to_pydantic(theme)
    assert style.metadata.title == "Theme"
    assert style.metadata.description == "From the base"
    assert style.metadata.keywords == ["roads", "dark"]
    assert style.variables == {"w": 3}
