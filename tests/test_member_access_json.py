"""Member access and indexing as `.` and `[]` operations in CartoSym-JSON."""

from __future__ import annotations

import pytest

from pycartosym import cql2
from pycartosym.converter import Converter

_A = {"property": "a"}


def _dot(base, member):
    return {"op": ".", "args": [base, member]}


def _at(base, index):
    return {"op": "[]", "args": [base, index]}


_CASES = [
    ("a.b", _dot(_A, "b")),
    ("a.b.c", _dot(_dot(_A, "b"), "c")),
    ("a[0]", _at(_A, 0)),
    ("a[0].b", _dot(_at(_A, 0), "b")),
    ("a.b[1]", _at(_dot(_A, "b"), 1)),
    ('"a.b"', {"property": "a.b"}),
]


@pytest.mark.parametrize(("text", "expected"), _CASES)
def test_a_path_is_read_as_operations(text, expected):
    assert cql2.to_cql2_json(cql2.parse_text(text)) == expected


@pytest.mark.parametrize(("text", "expr"), _CASES)
def test_the_operations_are_written_back_as_a_path(text, expr):
    assert cql2.to_cql2_text(expr) == text


def test_a_selector_and_a_value_use_the_operations():
    data = Converter().cscss_to_csjson(
        "R[zweckbestimmung[0].allgemein = 'x' and \"a.b\" = 3] "
        "{ marker: { elements: [ Dot { size: drehwinkel.value } ] }; }"
    )
    rule = data["stylingRules"][0]
    selector = rule["selector"]["args"][1]
    assert selector["args"][0]["args"][0] == _dot(
        _at({"property": "zweckbestimmung"}, 0), "allgemein"
    )
    assert selector["args"][1]["args"][0] == {"property": "a.b"}


def test_a_system_identifier_stays_a_system_identifier():
    assert cql2.to_cql2_json(cql2.parse_text("viz.sd")) == {"sysId": "viz.sd"}
