"""A pass that depends on a property is known from the values the property takes."""

from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path

import pytest

from pycartosym.codecs.maplibre import MaplibreWriter
from pycartosym.converter import Converter
from pycartosym.models.styles import Style

ROOT = Path(__file__).resolve().parent.parent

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


def test_a_pass_that_depends_on_a_property_is_written_with_its_values():
    writer = MaplibreWriter()
    writer.property_domains = {"level": [0, 1]}
    layers = writer.write(_style())["layers"]
    assert [
        (layer.get("filter"), layer["paint"]["line-color"]) for layer in layers
    ] == [
        (None, "gray"),
        (["==", ["get", "level"], 0], "red"),
        (["==", ["get", "level"], 1], "red"),
    ]


def test_a_pass_that_depends_on_a_property_needs_its_values():
    with pytest.raises(NotImplementedError):
        MaplibreWriter().write(_style())


def test_the_command_line_takes_the_values_of_a_property(tmp_path: Path):
    source = tmp_path / "roads.cscss"
    source.write_text(_SOURCE, encoding="utf-8")
    run = subprocess.run(
        [
            sys.executable,
            "-m",
            "pycartosym.cli",
            str(source),
            "-t",
            "maplibre",
            "--domain",
            "level=0,1",
        ],
        cwd=ROOT,
        capture_output=True,
        text=True,
    )
    assert run.returncode == 0, run.stderr
    assert len(json.loads(run.stdout)["layers"]) == 3
