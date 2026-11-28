"""Schema validation of SLD/SE and MapLibre styles.

SLD/SE documents are checked against the OGC XML Schemas shipped with the
package (SLD 1.0.0, and SLD 1.1.0 with SE 1.1.0), by libxml2 through
``lxml`` (the ``sld`` extra). MapLibre styles are checked by the official
validator of the style specification, ``gl-style-validate``, a Node program:
it is used when installed (on ``PATH``, or in the ``npx`` cache); nothing is
downloaded.
"""

from __future__ import annotations

import copy
import functools
import json
import shutil
import subprocess
import tempfile
from pathlib import Path
from typing import Any

__all__ = [
    "MAPLIBRE_VALIDATOR_PACKAGE",
    "ValidatorUnavailable",
    "maplibre_errors",
    "maplibre_validator_available",
    "sld_errors",
]

_SLD_SCHEMAS = Path(__file__).parent / "schemas" / "sld"

#: npm package of the MapLibre validator, pinned so that a new release of the
#: specification cannot change the result unnoticed.
MAPLIBRE_VALIDATOR_PACKAGE = "@maplibre/maplibre-gl-style-spec@26.6.0"
_MAPLIBRE_BIN = "gl-style-validate"

# GeoServer's <VendorOption> is not in the OGC schemas: it is removed before
# validation, so a GeoServer style is checked for everything else.
_VENDOR_OPTION = "VendorOption"


class ValidatorUnavailable(RuntimeError):
    """The validator for a format cannot be run on this machine."""


def _etree() -> Any:
    try:
        from lxml import etree
    except ImportError as e:  # pragma: no cover - depends on the extras
        raise ValidatorUnavailable(
            "validating SLD/SE needs lxml: pip install 'pycartosym[sld]'"
        ) from e
    return etree


@functools.cache
def _sld_schema(version: str) -> Any:
    etree = _etree()
    entry = _SLD_SCHEMAS / version / "StyledLayerDescriptor.xsd"
    if not entry.exists():
        raise ValueError(f"no schema for SLD {version} (1.0.0 or 1.1.0)")
    return etree.XMLSchema(etree.parse(str(entry)))


def sld_errors(xml: str | bytes | Any, version: str | None = None) -> list[str]:
    """Return the schema errors of an SLD/SE document (empty if it is valid).

    Args:
        xml: The document, as text, bytes or an ``lxml`` element (not
            modified).
        version: ``"1.0.0"`` or ``"1.1.0"``; by default the ``version``
            attribute of the root element, else 1.1.0.

    Returns:
        One message per error, with its line. GeoServer ``<VendorOption>``
        elements are not checked (they are not part of the OGC schema).

    Raises:
        ValidatorUnavailable: if ``lxml`` is not installed.
    """
    etree = _etree()
    if isinstance(xml, (str, bytes)):
        data = xml.encode("utf-8") if isinstance(xml, str) else xml
        try:
            root = etree.fromstring(data, etree.XMLParser(resolve_entities=False))
        except etree.XMLSyntaxError as e:
            return [f"not well-formed XML: {e}"]
    else:
        root = copy.deepcopy(xml)
    schema = _sld_schema(version or root.get("version") or "1.1.0")
    for element in list(root.iter(f"{{*}}{_VENDOR_OPTION}", _VENDOR_OPTION)):
        parent = element.getparent()
        if parent is not None:
            parent.remove(element)
    if schema.validate(root):
        return []
    return [f"line {e.line}: {e.message}" for e in schema.error_log]


def _maplibre_command() -> list[str] | None:
    """Return the command that runs the installed MapLibre validator, if any."""
    installed = shutil.which(_MAPLIBRE_BIN)
    if installed is not None:
        return [installed]
    npx = shutil.which("npx")
    if npx is not None:
        # --no: use the package only if it is already installed or cached.
        return [npx, "--no", "-p", MAPLIBRE_VALIDATOR_PACKAGE, _MAPLIBRE_BIN]
    return None


def maplibre_validator_available() -> bool:
    """Whether ``gl-style-validate`` (or ``npx``) is on ``PATH``."""
    return _maplibre_command() is not None


def maplibre_errors(style: dict[str, Any] | str) -> list[str]:
    """Return the errors of a MapLibre style (empty if it is valid).

    Args:
        style: The style, as a dict or as JSON text.

    Returns:
        The messages of ``gl-style-validate`` of severity ``error``.

    Raises:
        ValidatorUnavailable: if neither ``gl-style-validate`` nor the
            package in the ``npx`` cache can be run.
    """
    command = _maplibre_command()
    hint = (
        f"install it with: npm install -g {MAPLIBRE_VALIDATOR_PACKAGE} "
        f"(or run once: npx -p {MAPLIBRE_VALIDATOR_PACKAGE} {_MAPLIBRE_BIN} --help)"
    )
    if command is None:
        raise ValidatorUnavailable(f"{_MAPLIBRE_BIN} not found; {hint}")
    text = style if isinstance(style, str) else json.dumps(style)
    with tempfile.TemporaryDirectory() as folder:
        path = Path(folder) / "style.json"
        path.write_text(text, encoding="utf-8")
        try:
            proc = subprocess.run(
                [*command, "--json", str(path)],
                capture_output=True,
                text=True,
                timeout=120,
                check=False,
            )
        except (OSError, subprocess.TimeoutExpired) as e:
            raise ValidatorUnavailable(f"{_MAPLIBRE_BIN} failed to run: {e}") from e
    out = proc.stdout.strip()
    try:
        reported = json.loads(out) if out else []
    except json.JSONDecodeError:
        reported = None
    if not isinstance(reported, list):
        detail = (proc.stderr or proc.stdout).strip().splitlines()
        raise ValidatorUnavailable(
            f"{_MAPLIBRE_BIN} could not be run"
            + (f" ({detail[-1]})" if detail else "")
            + f"; {hint}"
        )
    return [
        str(e.get("message", e))
        for e in reported
        if not isinstance(e, dict) or e.get("severity", "error") == "error"
    ]
