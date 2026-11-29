"""Schema validation of SLD/SE and MapLibre styles.

SLD/SE documents are checked against the OGC XML Schemas shipped with the
package (SLD 1.0.0, and SLD 1.1.0 with SE 1.1.0), by libxml2 through ``lxml``
(the ``sld`` extra). GeoServer's ``<VendorOption>`` extension is checked
apart (see :func:`sld_errors`).

MapLibre styles are checked by the validator of the MapLibre style
specification, shipped with the package as one self-contained JavaScript
module (``_vendor/maplibre_style_spec``) and run with the ``node`` found on
``PATH``. Nothing is downloaded. Node runs it under its permission model: the
module may read itself and the style, and nothing else; it cannot write,
start a process or a worker. A Node release without a stable permission model
(before 22.13) is refused.
"""

from __future__ import annotations

import copy
import functools
import json
import os
import re
import shutil
import subprocess
import tempfile
from pathlib import Path
from typing import Any

__all__ = [
    "MAPLIBRE_VALIDATOR_VERSION",
    "MIN_NODE_VERSION",
    "ValidatorUnavailable",
    "maplibre_errors",
    "maplibre_validator_available",
    "sld_errors",
]

_SLD_SCHEMAS = Path(__file__).parent / "schemas" / "sld"

#: Version of ``@maplibre/maplibre-gl-style-spec`` whose validator is shipped.
MAPLIBRE_VALIDATOR_VERSION = "27.0.0"
_MAPLIBRE_VALIDATOR = (
    Path(__file__).parent / "_vendor" / "maplibre_style_spec" / "gl-style-validate.mjs"
)

#: Oldest Node release accepted: the first 22.x with a stable permission model.
MIN_NODE_VERSION = (22, 13, 0)

# GeoServer's <VendorOption> is outside the OGC schemas. GeoServer reads it,
# at any position among the children, in these elements (GeoTools' parser).
_VENDOR_OPTION = "VendorOption"
_VENDOR_OPTION_PARENTS = frozenset(
    {
        "FeatureTypeStyle",
        "Rule",
        "LineSymbolizer",
        "PolygonSymbolizer",
        "PointSymbolizer",
        "TextSymbolizer",
        "RasterSymbolizer",
        "Normalize",
        "Histogram",
    }
)

# Variables that would let the environment change what node runs or loads.
_NODE_ENV_DROPPED = ("NODE_OPTIONS", "NODE_PATH", "NODE_REPL_EXTERNAL_MODULE")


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


def sld_errors(
    xml: str | bytes | Any,
    version: str | None = None,
    *,
    geoserver: bool | None = None,
) -> list[str]:
    """Return the schema errors of an SLD/SE document (empty if it is valid).

    Args:
        xml: The document, as text, bytes or an ``lxml`` element (not
            modified).
        version: ``"1.0.0"`` or ``"1.1.0"``; by default the ``version``
            attribute of the root element, else 1.1.0.
        geoserver: Accept what GeoServer reads beyond the OGC schemas, at
            any position among the children as GeoServer does:
            ``<VendorOption name="...">value`` in ``FeatureTypeStyle``,
            ``Rule``, a symbolizer or a contrast method (a ``name``, only
            text); and for SLD 1.0.0, ``AnchorPoint``/``Displacement`` in a
            ``Graphic``, ``Graphic``/``Priority`` in a ``TextSymbolizer``,
            ``PerpendicularOffset`` in a ``LineSymbolizer``,
            ``Transformation``, ``Background``, ``InlineFeature``, an
            expression in ``Geometry``, ``Logarithmic``/``Exponential``
            contrast and ``Localized`` titles. Each is checked on its own,
            the rest against the OGC schema. ``False``: the OGC schema
            alone. ``None`` (default): ``True`` when the document has any.

    Returns:
        One message per error, with its line.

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
    version = version or root.get("version") or "1.1.0"
    schema = _sld_schema(version)
    errors: list[str] = []
    if geoserver is not False:
        # GeoServer's extensions; with geoserver=None, only if there are any.
        options = list(root.iter(f"{{*}}{_VENDOR_OPTION}", _VENDOR_OPTION))
        work = root if geoserver else copy.deepcopy(root)
        found = bool(options)
        extension_errors: list[str] = []
        if version == "1.0.0":
            extension_errors, has_extensions = _geoserver_extension_errors(work, schema)
            found = found or has_extensions
        if geoserver or found:
            if work is not root:
                root = work
                options = list(root.iter(f"{{*}}{_VENDOR_OPTION}", _VENDOR_OPTION))
            errors = [e for e in map(_vendor_option_error, options) if e is not None]
            errors += extension_errors
            for element in options:
                element.getparent().remove(element)
    if not schema.validate(root):
        errors += [f"line {e.line}: {e.message}" for e in schema.error_log]
    return sorted(errors, key=_line_number)


# GeoServer's other SLD 1.0.0 extensions (GeoTools' SLD 1.0 schema and
# parser): parent -> child -> how the child is checked. GeoServer reads them in
# any order among the children (its own poi.sld puts Displacement before Mark,
# which GeoTools' schema refuses), so they are checked on their own, then
# removed, and the rest of the document goes to the OGC schema.
_GEOSERVER_EXTENSIONS: dict[str, dict[str, str]] = {
    "Graphic": {"AnchorPoint": "element", "Displacement": "element"},
    "TextSymbolizer": {"Graphic": "element", "Priority": "parameter"},
    "LineSymbolizer": {"PerpendicularOffset": "element"},
    "FeatureTypeStyle": {"Transformation": "function"},
    "UserStyle": {"Background": "children"},
    "UserLayer": {"InlineFeature": "any"},
    "ContrastEnhancement": {"Logarithmic": "empty", "Exponential": "empty"},
    "Title": {"Localized": "text"},
    "Abstract": {"Localized": "text"},
}


def _local(element: Any) -> str:
    return str(element.tag).rsplit("}", 1)[-1]


def _geoserver_extension_errors(root: Any, schema: Any) -> tuple[list[str], bool]:
    """Check and remove GeoServer's SLD 1.0.0 extensions from *root*.

    Returns the errors found, and whether any extension was there.
    """
    etree = _etree()
    errors: list[str] = []
    found = False

    def check(element: Any, as_tag: str | None = None) -> None:
        copy_ = copy.deepcopy(element)
        if as_tag is not None:
            copy_.tag = as_tag
        if not schema.validate(etree.ElementTree(copy_)):
            errors.extend(f"line {e.line}: {e.message}" for e in schema.error_log)

    for parent in list(root.iter()):
        if not isinstance(parent.tag, str):
            continue
        extensions = _GEOSERVER_EXTENSIONS.get(_local(parent), {})
        for child in list(parent):
            if not isinstance(child.tag, str) or _local(child) not in extensions:
                continue
            kind = extensions[_local(child)]
            found = True
            where = f"line {child.sourceline}: {_local(child)}"
            if kind == "element":
                check(child)
            elif kind == "parameter":
                # A ParameterValueType, as PerpendicularOffset in the OGC schema.
                check(child, as_tag="{http://www.opengis.net/sld}PerpendicularOffset")
            elif kind == "function":
                functions = [c for c in child if isinstance(c.tag, str)]
                if len(functions) != 1 or _local(functions[0]) != "Function":
                    errors.append(f"{where} must hold one ogc:Function")
                else:
                    check(functions[0])
            elif kind == "children":
                for grandchild in child:
                    if isinstance(grandchild.tag, str):
                        check(grandchild)
            elif kind in ("empty", "text") and len(child):
                errors.append(f"{where} has child elements")
            parent.remove(child)
        if _local(parent) == "Geometry":
            # GeoServer: any expression, not only ogc:PropertyName.
            for child in list(parent):
                if isinstance(child.tag, str) and _local(child) != "PropertyName":
                    found = True
                    check(child)
                    placeholder = etree.Element(
                        "{http://www.opengis.net/ogc}PropertyName"
                    )
                    placeholder.text = "geometry"
                    parent.replace(child, placeholder)
    return errors, found


def _vendor_option_error(element: Any) -> str | None:
    """Return why a GeoServer ``<VendorOption>`` is misused, or None."""
    where = f"line {element.sourceline}: VendorOption"
    parent = element.getparent()
    parent_name = parent.tag.rsplit("}", 1)[-1] if parent is not None else None
    if parent_name not in _VENDOR_OPTION_PARENTS:
        return f"{where} is not allowed in {parent_name}"
    if not element.get("name"):
        return f"{where} has no name attribute"
    if len(element):
        return f"{where} has child elements; its value is text"
    return None


def _line_number(message: str) -> int:
    match = re.match(r"line (\d+)", message)
    return int(match.group(1)) if match else 0


def _node_env() -> dict[str, str]:
    return {k: v for k, v in os.environ.items() if k not in _NODE_ENV_DROPPED}


def _node_version(node: str) -> tuple[int, ...] | None:
    try:
        out = subprocess.run(
            [node, "--version"],
            capture_output=True,
            text=True,
            timeout=10,
            check=False,
            env=_node_env(),
        ).stdout
    except (OSError, subprocess.TimeoutExpired):
        return None
    match = re.fullmatch(r"v(\d+)\.(\d+)\.(\d+)\s*", out)
    return tuple(int(n) for n in match.groups()) if match else None


def _node() -> str:
    """Return the path of a usable ``node``, or raise ValidatorUnavailable."""
    node = shutil.which("node")
    minimum = ".".join(map(str, MIN_NODE_VERSION))
    if node is None:
        raise ValidatorUnavailable(
            f"validating MapLibre needs Node.js {minimum} or later (node not found)"
        )
    version = _node_version(node)
    if version is None or version < MIN_NODE_VERSION:
        found = ".".join(map(str, version)) if version else "unknown"
        raise ValidatorUnavailable(
            f"validating MapLibre needs Node.js {minimum} or later "
            f"(found {found} at {node}); older releases have no stable "
            "permission model and may lack security fixes"
        )
    return node


def maplibre_validator_available() -> bool:
    """Whether a Node.js release that can run the MapLibre validator is on PATH."""
    try:
        _node()
    except ValidatorUnavailable:
        return False
    return True


def maplibre_errors(style: dict[str, Any] | str) -> list[str]:
    """Return the errors of a MapLibre style (empty if it is valid).

    Args:
        style: The style, as a dict or as JSON text.

    Returns:
        The messages of the specification's validator of severity ``error``.

    Raises:
        ValidatorUnavailable: if no suitable Node.js is installed, or the
            validator fails to run.
    """
    node = _node()
    text = style if isinstance(style, str) else json.dumps(style)
    with tempfile.TemporaryDirectory() as folder:
        path = Path(folder) / "style.json"
        path.write_text(text, encoding="utf-8")
        command = [
            node,
            "--permission",
            f"--allow-fs-read={_MAPLIBRE_VALIDATOR}",
            f"--allow-fs-read={path}",
            str(_MAPLIBRE_VALIDATOR),
            "--json",
            str(path),
        ]
        try:
            proc = subprocess.run(
                command,
                capture_output=True,
                text=True,
                timeout=60,
                check=False,
                cwd=folder,
                env=_node_env(),
            )
        except (OSError, subprocess.TimeoutExpired) as e:
            raise ValidatorUnavailable(f"the MapLibre validator failed: {e}") from e
    out = proc.stdout.strip()
    try:
        reported = json.loads(out) if out else []
    except json.JSONDecodeError:
        reported = None
    if not isinstance(reported, list) or (proc.returncode != 0 and not reported):
        detail = (proc.stderr or proc.stdout).strip().splitlines()
        raise ValidatorUnavailable(
            "the MapLibre validator failed" + (f": {detail[-1]}" if detail else "")
        )
    return [
        str(e.get("message", e))
        for e in reported
        if not isinstance(e, dict) or e.get("severity", "error") == "error"
    ]
