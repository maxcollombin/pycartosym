"""Metadata.id: CartoSym-JSON, CartoSym-CSS and SLD/SE (UserStyle Name)."""

import pytest
from lxml import etree

from pycartosym.codecs.sld._dialect import SE_1_1_0, SLD_1_0_0
from pycartosym.codecs.sld.reader import SldReader
from pycartosym.codecs.sld.writer import SldWriter
from pycartosym.converter import Converter
from pycartosym.models.styles import Metadata, Style

from ._xsd import assert_sld_valid

CSJSON = {
    "metadata": {"id": "landuse", "title": "Land use"},
    "stylingRules": [{"symbolizer": {"fill": {"color": "#ff0000"}}}],
}


def test_metadata_accepts_id():
    assert Metadata(id="landuse").id == "landuse"


def test_csjson_id_round_trips_through_cscss():
    converter = Converter()
    cscss = converter.csjson_to_cscss(CSJSON)
    assert ".id 'landuse'" in cscss
    assert converter.cscss_to_csjson(cscss)["metadata"]["id"] == "landuse"


@pytest.mark.parametrize("dialect", [SE_1_1_0, SLD_1_0_0])
def test_id_round_trips_through_sld_user_style_name(dialect):
    style = Style.from_dict(CSJSON)
    xml = SldWriter(dialect).write(style)
    root = etree.fromstring(xml.encode())
    names = root.xpath("//*[local-name()='UserStyle']/*[local-name()='Name']")
    assert [n.text for n in names] == ["landuse"]
    if dialect is SE_1_1_0:  # the bundled XSDs validate SE 1.1.0 only
        assert_sld_valid(xml)
    assert SldReader(dialect).read(xml).metadata.id == "landuse"
