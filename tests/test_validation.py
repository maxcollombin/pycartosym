"""`pycartosym.validation`: SLD/SE against the shipped OGC schemas, MapLibre."""

from __future__ import annotations

import re
import subprocess
import sys
from pathlib import Path

import pytest

from pycartosym import Converter
from pycartosym.codecs import get_codec
from pycartosym.validation import (
    MAPLIBRE_VALIDATOR_VERSION,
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

    def test_geoserver_vendor_options(self):
        xml = _sld("sld:1.0.0").replace(
            "</PointSymbolizer>",
            '<VendorOption name="labelAllGroup">true</VendorOption></PointSymbolizer>',
            1,
        )
        assert sld_errors(xml, "1.0.0") == []  # GeoServer's, recognised
        assert sld_errors(xml, "1.0.0", geoserver=True) == []
        errors = sld_errors(xml, "1.0.0", geoserver=False)  # pure OGC
        assert errors and "VendorOption" in errors[0]

    def test_a_vendor_option_may_come_first(self):
        # As in GeoServer's own pattern_polygon.sld.
        xml = _sld("sld:1.0.0").replace(
            "<PointSymbolizer>",
            '<PointSymbolizer><VendorOption name="x">1</VendorOption>',
            1,
        )
        assert sld_errors(xml, "1.0.0") == []

    def test_a_misused_vendor_option_is_reported(self):
        base = _sld("sld:1.0.0")
        misplaced = base.replace(
            "<Name>", '<VendorOption name="x">1</VendorOption><Name>', 1
        )
        assert "is not allowed in" in sld_errors(misplaced, geoserver=True)[0]
        nameless = base.replace(
            "</PointSymbolizer>", "<VendorOption>1</VendorOption></PointSymbolizer>", 1
        )
        assert "no name" in sld_errors(nameless)[0]
        nested = base.replace(
            "</PointSymbolizer>",
            '<VendorOption name="x"><a/></VendorOption></PointSymbolizer>',
            1,
        )
        assert "child elements" in sld_errors(nested)[0]

    def test_vendor_options_in_sld_1_1(self):
        xml = _sld().replace(
            "</se:PointSymbolizer>",
            '<se:VendorOption name="x">1</se:VendorOption></se:PointSymbolizer>',
            1,
        )
        assert sld_errors(xml, "1.1.0") == []
        assert sld_errors(xml, "1.1.0", geoserver=False)

    def test_an_element_is_not_modified(self):
        from lxml import etree

        xml = _sld("sld:1.0.0").replace(
            "</PointSymbolizer>",
            '<VendorOption name="x">1</VendorOption></PointSymbolizer>',
            1,
        )
        root = etree.fromstring(xml.encode())
        assert sld_errors(root, "1.0.0", geoserver=False)
        assert sld_errors(root, "1.0.0", geoserver=True) == []
        assert b"VendorOption" in etree.tostring(root)

    def test_unknown_version(self):
        with pytest.raises(ValueError):
            sld_errors(_sld(), "2.0.0")


VALIDATOR = ROOT / "src/pycartosym/_vendor/maplibre_style_spec/gl-style-validate.mjs"
needs_node = pytest.mark.skipif(
    not maplibre_validator_available(), reason="Node.js >= 22.13 not available"
)


class TestMaplibre:
    def test_vendored_validator_is_the_recorded_one(self):
        import hashlib

        digest = hashlib.sha256(VALIDATOR.read_bytes()).hexdigest()
        assert digest == (
            "efa0ab93c190433bf278647a1d7a5c0705a973b01f76c78eff126b77369f2ec8"
        )
        readme = (VALIDATOR.parent / "README.md").read_text(encoding="utf-8")
        assert digest in readme
        assert f"**{MAPLIBRE_VALIDATOR_VERSION}**" in readme

    def test_vendored_validator_imports_only_node_builtins(self):
        text = VALIDATOR.read_text(encoding="utf-8")
        imports = re.findall(r"^import .* from \"([^\"]+)\";$", text, re.M)
        assert imports and all(m.startswith("node:") for m in imports)
        assert "import(" not in text.replace("import()", "")

    def test_unavailable_without_node(self, monkeypatch):
        monkeypatch.setattr("shutil.which", lambda name: None)
        assert not maplibre_validator_available()
        with pytest.raises(ValidatorUnavailable, match="Node.js 22.13"):
            maplibre_errors({"version": 8, "sources": {}, "layers": []})

    def test_old_node_is_refused(self, monkeypatch):
        monkeypatch.setattr("shutil.which", lambda name: "/usr/bin/node")
        monkeypatch.setattr(
            "pycartosym.validation._node_version", lambda node: (20, 18, 0)
        )
        assert not maplibre_validator_available()
        with pytest.raises(ValidatorUnavailable, match="found 20.18.0"):
            maplibre_errors("{}")

    @needs_node
    def test_valid_style(self):
        assert maplibre_errors({"version": 8, "sources": {}, "layers": []}) == []

    @needs_node
    def test_errors_of_an_invalid_style(self):
        errors = maplibre_errors(
            {"version": 8, "sources": {}, "layers": [{"id": "a", "type": "bogus"}]}
        )
        assert any('"source"' in e for e in errors)
        assert any("bogus" in e for e in errors)

    @needs_node
    def test_node_options_from_the_environment_are_ignored(self, monkeypatch):
        # NODE_OPTIONS could load code before the validator (--require):
        # it is dropped from the validator's environment.
        monkeypatch.setenv("NODE_OPTIONS", "--require=/nonexistent/hook.js")
        assert maplibre_errors({"version": 8, "sources": {}, "layers": []}) == []

    @needs_node
    def test_cli_validates_a_maplibre_input_before_converting(self, tmp_path: Path):
        style = tmp_path / "s.maplibre.json"
        style.write_text(
            '{"version": 8, "sources": {}, "layers": [{"id": "a", "type": "bogus"}]}'
        )
        out = tmp_path / "s.cs.json"
        r = subprocess.run(
            [
                sys.executable,
                "-m",
                "pycartosym",
                str(style),
                "-o",
                str(out),
                "--validate",
            ],
            capture_output=True,
            text=True,
            cwd=ROOT,
        )
        assert r.returncode == 3, r.stderr
        assert "in the input" in r.stderr
        assert not out.exists()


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


class TestGeoserverExtensions:
    """GeoServer's SLD 1.0.0 extensions other than VendorOption (#297)."""

    POI = ROOT / "tests/fixtures/geoserver-sld/poi.sld"

    def test_displacement_in_a_graphic_any_position(self):
        # GeoServer's own poi.sld puts Displacement before Mark.
        xml = self.POI.read_bytes()
        assert sld_errors(xml) == []
        assert sld_errors(xml, geoserver=True) == []
        strict = sld_errors(xml, geoserver=False)
        assert strict and "Displacement" in strict[0]

    def test_the_content_of_an_extension_is_checked(self):
        xml = self.POI.read_bytes().replace(
            b"<DisplacementX>5</DisplacementX>",
            b"<DisplacementX>5</DisplacementX><Bogus/>",
        )
        errors = sld_errors(xml)
        assert len(errors) == 1 and "Bogus" in errors[0]

    def test_an_extension_in_the_wrong_parent_is_reported(self):
        xml = _sld("sld:1.0.0").replace(
            "</PointSymbolizer>",
            "<PerpendicularOffset>2</PerpendicularOffset></PointSymbolizer>",
            1,
        )
        errors = sld_errors(xml, geoserver=True)
        assert errors and "PerpendicularOffset" in errors[0]

    @pytest.mark.parametrize(
        "parent_end, extension",
        [
            ("</TextSymbolizer>", "<Priority>10</Priority>"),
            ("</LineSymbolizer>", "<PerpendicularOffset>3</PerpendicularOffset>"),
        ],
    )
    def test_symbolizer_extensions(self, parent_end, extension):
        for path in sorted((ROOT / "tests/fixtures/geoserver-sld").glob("*.sld")):
            text = path.read_text(encoding="utf-8")
            if parent_end in text:
                xml = text.replace(parent_end, extension + parent_end, 1)
                assert sld_errors(xml) == [], path.name
                return
        pytest.skip(f"no fixture with {parent_end}")

    def test_geometry_given_by_an_expression(self):
        xml = _sld("sld:1.0.0").replace(
            "<PointSymbolizer>",
            '<PointSymbolizer><Geometry><ogc:Function name="centroid">'
            "<ogc:PropertyName>the_geom</ogc:PropertyName></ogc:Function>"
            "</Geometry>",
            1,
        )
        if 'xmlns:ogc="' not in xml:
            pytest.skip("no ogc namespace in this document")
        assert sld_errors(xml) == []
        assert sld_errors(xml, geoserver=False)

    def test_every_geoserver_sample_is_valid(self):
        for path in sorted((ROOT / "tests/fixtures/geoserver-sld").glob("*.sld")):
            assert sld_errors(path.read_bytes()) == [], path.name
