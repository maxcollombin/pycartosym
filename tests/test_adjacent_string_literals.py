"""Adjacent text literals are one: `'a' 'b'` is `ab` (OGC #259)."""

from __future__ import annotations

import pytest

from pycartosym import cql2
from pycartosym._literal import join_adjacent_literals
from pycartosym.converter import Converter


@pytest.mark.parametrize(
    ("raw", "expected"),
    [
        ("'a'", "a"),
        ("'a' 'b'", "ab"),
        ("'a '  'b'", "a b"),
        ("'a'\n   'b'", "ab"),
        ("'it''s' 'x'", "it'sx"),
        ("'it\\'s'", "it's"),
    ],
)
def test_the_parts_are_joined_with_nothing_added(raw, expected):
    assert join_adjacent_literals(raw) == expected


@pytest.mark.parametrize("raw", ["a", "'a' b", "'a", '"a" "b"', ""])
def test_something_else_than_literals_is_not_one(raw):
    assert join_adjacent_literals(raw) is None


def _symbolizer_text(source: str) -> str:
    data = Converter().cscss_to_csjson(source)
    return data["stylingRules"][0]["symbolizer"]["label"]["elements"][0]["text"]


@pytest.mark.parametrize(
    ("literals", "expected"), [("'a' 'b'", "ab"), ("'a ' 'b'", "a b")]
)
def test_expressions_and_metadata_join_the_same_way(literals, expected):
    converter = Converter()
    selector = converter.cscss_to_csjson(f"L[name = {literals}] {{ opacity: 1; }}")
    assert selector["stylingRules"][0]["selector"]["args"][1]["args"][1] == expected
    assert cql2.to_cql2_json(cql2.parse_text(literals)) == expected
    text = _symbolizer_text(
        f"L {{ label: {{ elements: [ Text {{ text: {literals} }} ] }}; }}"
    )
    assert text == expected
    metadata = converter.cscss_to_csjson(f".abstract {literals}\nL {{ opacity: 1; }}")
    assert metadata["metadata"]["description"] == expected
