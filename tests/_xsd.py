"""XML-Schema validation of SLD output against the OGC schemas shipped with pycartosym.

Helper for the SLD/SE tests (SLD 1.1.0 / SE 1.1.0) and the SLD 1.0.0 corpus
tests — not a test module itself. It goes through
:func:`pycartosym.validation.sld_errors`, the validator of ``cartosym
validate`` and ``--validate``, so both check the same thing.
"""

from __future__ import annotations

from pycartosym.validation import sld_errors


def sld_validation_errors(xml: str) -> list[str]:
    """Return the SLD 1.1.0 / SE 1.1.0 schema errors of *xml* (empty if valid)."""
    return sld_errors(xml, "1.1.0")


def assert_sld_valid(xml: str, *, label: str = "") -> None:
    """Assert that *xml* is a schema-valid SLD 1.1.0 / SE 1.1.0 document."""
    _assert_valid(sld_validation_errors(xml), "SLD/SE", label)


def assert_sld10_valid(xml: str, *, label: str = "") -> None:
    """Assert that *xml* is a schema-valid SLD 1.0.0 document."""
    _assert_valid(sld_errors(xml, "1.0.0"), "SLD 1.0.0", label)


def _assert_valid(errors: list[str], kind: str, label: str) -> None:
    if errors:
        prefix = f"{label}: " if label else ""
        raise AssertionError(
            prefix
            + f"{len(errors)} {kind} schema violation(s):\n  "
            + "\n  ".join(errors)
        )
