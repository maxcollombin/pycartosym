"""Validate a MapLibre style dict against the official style specification.

Goes through :func:`pycartosym.validation.maplibre_errors`, which runs the
specification's validator shipped with the package under Node. Skips when no
suitable Node.js is installed, so the suite still runs without Node.
"""

from __future__ import annotations

import pytest

from pycartosym.validation import maplibre_errors, maplibre_validator_available


def maplibre_spec_available() -> bool:
    """True if the MapLibre validator can be run (a recent enough Node.js)."""
    return maplibre_validator_available()


def assert_maplibre_valid(style: dict) -> None:
    """Fail the calling test if *style* is not a valid MapLibre style."""
    if not maplibre_validator_available():
        pytest.skip("Node.js not available — cannot run the MapLibre validator")
    errors = maplibre_errors(style)
    if errors:
        lines = "\n".join(f"  - {e}" for e in errors)
        pytest.fail(f"style is not spec-valid:\n{lines}")
