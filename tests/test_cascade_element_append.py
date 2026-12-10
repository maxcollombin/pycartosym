"""An indexed element update adds an element only at ``index == length``."""

from __future__ import annotations

import logging

from pycartosym.codecs._cascade import _merge_elements

_A = {"type": "Dot"}
_B = {"type": "Text", "text": "b"}
_C = {"type": "Image"}


def test_an_update_replaces_an_element():
    update = [{"index": 0, "value": _B}]
    assert _merge_elements([_A], update) == [_B]


def test_an_update_at_the_length_adds_an_element():
    update = [{"index": 2, "value": _C}]
    assert _merge_elements([_A, _B], update) == [_A, _B, _C]


def test_updates_in_order_can_add_several_elements():
    updates = [{"index": 1, "value": _B}, {"index": 2, "value": _C}]
    assert _merge_elements([_A], updates) == [_A, _B, _C]


def test_an_update_past_the_length_is_ignored_with_a_warning(caplog):
    update = [{"index": 5, "value": _C}]
    with caplog.at_level(logging.WARNING):
        assert _merge_elements([_A, _B], update) == [_A, _B]
    assert "index 5" in caplog.text


def test_an_update_of_nothing_adds_the_first_element():
    assert _merge_elements(None, [{"index": 0, "value": _A}]) == [_A]
