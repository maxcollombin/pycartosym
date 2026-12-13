"""CartoSym-JSON schema test documents from cartosym-draft-check.

`tests/data/cartosym_schema_cases.json` holds the Part 1 test documents of
cartosym-draft-check (https://github.com/henrik716/cartosym-draft-check, MIT),
each with the outcome expected for the revised schema of
opengeospatial/cartographic-symbology#188. Change the cases in that repository
and export them again, not here.

What is tested: the models read every valid document, the bundled schema
accepts it, and the bundled schema rejects every invalid document. The models
are not tested on the invalid documents: they convert, they do not validate.
"""

from __future__ import annotations

import gzip
import json
from pathlib import Path
from typing import Any

import pytest
from jsonschema import Draft202012Validator

from pycartosym.models.styles import Style

_DATA = Path(__file__).parent / "data" / "cartosym_schema_cases.json.gz"
_SCHEMA = (
    Path(__file__).parent.parent
    / "src"
    / "pycartosym"
    / "schemas"
    / "CartoSym-JSON.schema.json"
)
_VALID: list[dict[str, Any]] = [
    c for c in json.loads(gzip.decompress(_DATA.read_bytes()))["cases"] if c["valid"]
]


def _validator() -> Any:
    schema = json.loads(_SCHEMA.read_text(encoding="utf-8"))
    return Draft202012Validator(schema)


# Valid in the exported cases, rejected by the current schema of the standard
# (an element update is an array, not a lone object): drop the entry when the
# cases are exported again.
_OUTDATED = {"other: clause 16 elements index example"} | {
    # A variable is now referenced by name, not with ``$ref``.
    f"other: variable {what}"
    for what in (
        "in comparison",
        "as selector",
        "as width",
        "as color",
        "in arithmetic",
        "as text",
        "as graphic",
        "in an included file",
    )
}
# Valid in the exported cases, no longer read by the models (a dotpattern is no
# longer defined): drop the entries when the cases are exported again.
_OUTDATED_MODELS = {
    "other: dotpattern distance object",
    "other: dotpattern distance property",
    "other: dotpattern distance array",
}


def _id(case: dict[str, Any]) -> str:
    return f"{case['set']}: {case['name']}"


def _expect_readable(case: dict[str, Any]) -> Any:
    marks = []
    if _id(case) in _OUTDATED_MODELS:
        marks.append(pytest.mark.xfail(strict=True, reason="outdated exported case"))
    return pytest.param(case, id=_id(case), marks=marks)


@pytest.mark.parametrize("case", [_expect_readable(c) for c in _VALID])
def test_models_read_a_valid_document(case):
    Style.from_dict(case["document"])


def _expect_valid(case: dict[str, Any]) -> Any:
    marks = []
    if _id(case) in _OUTDATED:
        marks.append(pytest.mark.xfail(strict=True, reason="outdated exported case"))
    return pytest.param(case, id=_id(case), marks=marks)


@pytest.mark.parametrize("case", [_expect_valid(c) for c in _VALID])
def test_bundled_schema_accepts_a_valid_document(case):
    assert _validator().is_valid(case["document"])


_INVALID: list[dict[str, Any]] = [
    c
    for c in json.loads(gzip.decompress(_DATA.read_bytes()))["cases"]
    if not c["valid"]
]


# Invalid in the exported cases, accepted by the current schema of the standard
# (a - with one argument is a negation; a dotpattern is no longer defined):
# drop the entry when the cases are exported again.
_OUTDATED_INVALID = {
    "expressions: -(x)",
    "other: dotpattern distance 3 items",
    "other: dotpattern distance junk key",
}


def _expect_invalid(case: dict[str, Any]) -> Any:
    marks = []
    if _id(case) in _OUTDATED_INVALID:
        marks.append(pytest.mark.xfail(strict=True, reason="outdated exported case"))
    return pytest.param(case, id=_id(case), marks=marks)


@pytest.mark.parametrize("case", [_expect_invalid(c) for c in _INVALID])
def test_bundled_schema_rejects_an_invalid_document(case):
    assert not _validator().is_valid(case["document"])


def test_text_alignment_is_written_horizontal_vertical_and_reads_the_old_names():
    from pycartosym.models.symbolizers import TextAlignment

    for doc in (
        {"horizontal": "left", "vertical": "top"},
        {"hAlignment": "left", "vAlignment": "top"},
    ):
        assert TextAlignment.model_validate(doc).model_dump(
            by_alias=True, exclude_none=True
        ) == {"horizontal": "left", "vertical": "top"}
