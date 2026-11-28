"""`pycartosym.validation`: SLD/SE against the shipped OGC schemas, MapLibre."""

from __future__ import annotations

import json
import os
import subprocess
import sys
from pathlib import Path

import pytest

from pycartosym import Converter
from pycartosym.codecs import get_codec
from pycartosym.validation import (
    ValidatorUnavailable,
    maplibre_errors,
    maplibre_validator_available,
    sld_errors,
)

ROOT = Path(__file__).resolve().parent.parent
EXAMPLES = ROOT / "examples"


def _sld(fmt: str = "sld") -> str:
    style = Converter().csjson_to_style(
        Converter().cscss_to_csjson(EXAMPLES / "13-vector-point-circle.cscss")
    )
    return str(get_codec(fmt).write(style))


class TestSld:
    def test_writer_output_is_valid(self):
        assert sld_errors(_sld(), "1.1.0") == []

    def test_sld_1_0_output_is_valid(self):
        assert sld_errors(_sld("sld:1.0.0"), "1.0.0") == []

    def test_version_comes_from_the_document(self):
        assert sld_errors(_sld("sld:1.0.0")) == []

    def test_an_unknown_element_is_reported_with_its_line(self):
        xml = _sld().replace("</se:Name>", "</se:Name><se:Bogus/>", 1)
        errors = sld_errors(xml, "1.1.0")
        assert errors
        assert errors[0].startswith("line ")
        assert "Bogus" in errors[0]

    def test_not_well_formed(self):
        assert sld_errors("<a>", "1.1.0")[0].startswith("not well-formed XML")

    def test_geoserver_vendor_options_are_not_checked(self):
        xml = _sld("sld:1.0.0").replace(
            "</PointSymbolizer>",
            '<VendorOption name="labelAllGroup">true</VendorOption></PointSymbolizer>',
            1,
        )
        assert "VendorOption" in xml
        assert sld_errors(xml, "1.0.0") == []

    def test_an_element_is_not_modified(self):
        from lxml import etree

        xml = _sld("sld:1.0.0").replace(
            "</PointSymbolizer>",
            '<VendorOption name="x">1</VendorOption></PointSymbolizer>',
            1,
        )
        root = etree.fromstring(xml.encode())
        assert sld_errors(root, "1.0.0") == []
        assert b"VendorOption" in etree.tostring(root)

    def test_unknown_version(self):
        with pytest.raises(ValueError):
            sld_errors(_sld(), "2.0.0")


@pytest.fixture
def fake_validator(tmp_path: Path, monkeypatch) -> Path:
    """Put a fake `gl-style-validate` on PATH that reports one error."""
    if os.name == "nt":
        pytest.skip("POSIX shell script")
    script = tmp_path / "gl-style-validate"
    report = [{"message": "layers[0]: missing required property", "severity": "error"}]
    script.write_text(f"#!/bin/sh\necho '{json.dumps(report)}'\n", encoding="utf-8")
    script.chmod(0o755)
    monkeypatch.setenv("PATH", str(tmp_path))
    return script


class TestMaplibre:
    def test_unavailable_without_node(self, monkeypatch, tmp_path: Path):
        monkeypatch.setenv("PATH", str(tmp_path))
        assert not maplibre_validator_available()
        with pytest.raises(ValidatorUnavailable, match="npm install"):
            maplibre_errors({"version": 8, "sources": {}, "layers": []})

    def test_errors_of_the_validator(self, fake_validator: Path):
        assert maplibre_validator_available()
        assert maplibre_errors("{}") == ["layers[0]: missing required property"]

    def test_cli_validate_uses_it(self, fake_validator: Path, tmp_path: Path):
        style = tmp_path / "s.maplibre.json"
        style.write_text('{"version": 8, "sources": {}, "layers": []}')
        r = subprocess.run(
            [sys.executable, "-m", "pycartosym", "validate", str(style), "--json"],
            capture_output=True,
            text=True,
            cwd=ROOT,
            env={**os.environ},
        )
        assert r.returncode == 3, r.stderr
        data = json.loads(r.stdout)
        assert data["valid"] is False, data
        assert data["errors"] == [{"message": "layers[0]: missing required property"}]


def test_cli_validate_an_sld_file(tmp_path: Path):
    good = tmp_path / "good.sld"
    good.write_text(_sld(), encoding="utf-8")
    bad = tmp_path / "bad.sld"
    bad.write_text(_sld().replace("</se:Name>", "</se:Name><se:Bogus/>", 1))
    r = subprocess.run(
        [sys.executable, "-m", "pycartosym", "validate", str(good), str(bad)],
        capture_output=True,
        text=True,
        cwd=ROOT,
    )
    assert r.returncode == 3
    assert "valid SLD/SE" in r.stdout
    assert "Bogus" in r.stderr
