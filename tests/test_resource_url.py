"""Resource: ``url`` replaces the former ``uri``, still read."""

from pycartosym.converter import Converter
from pycartosym.models.symbolizers import Resource


def test_uri_is_read_as_url():
    resource = Resource(uri="http://example.com/x.png")
    assert resource.url == "http://example.com/x.png"
    assert "uri" not in resource.model_dump(exclude_none=True)


def test_url_wins_over_uri():
    assert Resource(url="a", uri="b").url == "a"


def test_cartosym_css_reads_uri_and_writes_url():
    cscss = "P { marker: { elements: [ Image { image: { uri: 'a.svg' } } ] }; }"
    csjson = Converter().cscss_to_csjson(cscss)
    element = csjson["stylingRules"][0]["symbolizer"]["marker"]["elements"][0]
    assert element["image"] == {"url": "a.svg"}
    assert "image: {url: 'a.svg'}" in Converter().csjson_to_cscss(csjson)
