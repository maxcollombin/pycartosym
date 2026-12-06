"""Marker element updates: an array of ``{index, value}`` in CartoSym-JSON."""

from pycartosym.converter import Converter
from pycartosym.models.styles import Style

UPDATE = {"index": 1, "value": {"alter": True, "color": "red"}}


def _document(elements) -> dict:
    return {
        "stylingRules": [
            {"symbolizer": {"marker": {"alter": True, "elements": elements}}}
        ]
    }


def _written(csjson: dict):
    out = Converter().cscss_to_csjson(Converter().csjson_to_cscss(csjson))
    return out["stylingRules"][0]["symbolizer"]["marker"]["elements"]


def test_lone_object_is_read_as_a_one_entry_array():
    style = Style.from_dict(_document(UPDATE))
    assert style.styling_rules[0].symbolizer.marker.elements == [UPDATE]


def test_update_without_type_is_accepted_and_written_without_type():
    assert _written(_document([UPDATE])) == [UPDATE]


def test_two_updates_round_trip_through_cartosym_css():
    second = {"index": 0, "value": {"alter": True, "opacity": 0.5}}
    assert _written(_document([second, UPDATE])) == [second, UPDATE]
