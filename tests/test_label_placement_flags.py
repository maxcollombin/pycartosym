"""Label placement: ``curvesWithLine`` and ``alternate`` (OGC Part 1 draft)."""

import pytest

from pycartosym.converter import Converter
from pycartosym.models.styles import Style


def _label_placement(placement: dict) -> dict:
    return {
        "stylingRules": [
            {"symbolizer": {"label": {"elements": [], "placement": placement}}}
        ]
    }


def _written_placement(csjson: dict) -> dict:
    out = Converter().cscss_to_csjson(Converter().csjson_to_cscss(csjson))
    return out["stylingRules"][0]["symbolizer"]["label"]["placement"]


def test_flags_are_accepted_by_the_model():
    style = Style.from_dict(
        _label_placement({"curvesWithLine": False, "alternate": True})
    )
    placement = style.styling_rules[0].symbolizer.label.placement
    assert placement.curves_with_line is False
    assert placement.alternate is True


def test_flags_default_to_absent():
    style = Style.from_dict(_label_placement({"minSpacing": 4}))
    placement = style.styling_rules[0].symbolizer.label.placement
    assert placement.curves_with_line is None and placement.alternate is None


@pytest.mark.parametrize("curves", [True, False])
@pytest.mark.parametrize("alternate", [True, False])
def test_flags_round_trip_through_cartosym_css(curves, alternate):
    placement = _written_placement(
        _label_placement({"curvesWithLine": curves, "alternate": alternate})
    )
    assert placement["curvesWithLine"] is curves
    assert placement["alternate"] is alternate


def test_flag_expression_round_trips_through_cartosym_css():
    expr = {"op": "=", "args": [{"property": "kind"}, "road"]}
    placement = _written_placement(_label_placement({"alternate": expr}))
    assert placement["alternate"] == expr
