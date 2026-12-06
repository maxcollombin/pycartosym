"""Metadata: the retired ``abstract`` is read as ``description``."""

from pycartosym.converter import Converter
from pycartosym.models.styles import Metadata


def test_abstract_is_read_as_description():
    metadata = Metadata(abstract="Old text")
    assert metadata.description == "Old text"
    assert "abstract" not in metadata.model_dump(by_alias=True, exclude_none=True)


def test_abstract_follows_the_description():
    assert Metadata(description="d", abstract="a").description == "d\na"


def test_cartosym_css_writes_description_not_abstract():
    csjson = Converter().cscss_to_csjson(
        ".abstract 'Old text'\n[Base]\n{ visibility: true; }"
    )
    assert csjson["metadata"] == {"description": "Old text"}
    assert ".abstract" not in Converter().csjson_to_cscss(csjson)
