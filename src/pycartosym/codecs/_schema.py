"""Values that the properties of a feature can take, from its schema.

The schema is the logical schema of a feature type, a JSON Schema with one
member per property, as OGC API - Features serves it at
``/collections/{id}/schema``. A style that draws a feature in a pass computed
from a property (``[viz.pass = 2 * level + 1]``) needs them: SLD/SE and
MapLibre fix the order of their layers before any feature is read.
"""

from __future__ import annotations

import math
from collections.abc import Mapping
from typing import Any

# a property with more values than this is left unbounded: one layer per value
_MAX_VALUES = 100


def _is_number(value: Any) -> bool:
    return isinstance(value, (int, float)) and not isinstance(value, bool)


def _values(definition: Mapping[str, Any]) -> list[Any] | None:
    """The numbers a property can be, or ``None`` if not a short list of them."""
    values = definition.get("enum")
    if values is None and "const" in definition:
        values = [definition["const"]]
    if values is not None:
        numbers = [v for v in values if v is not None]
        if not numbers or len(numbers) > _MAX_VALUES:
            return None
        return numbers if all(map(_is_number, numbers)) else None

    types = definition.get("type")
    if "integer" not in (types if isinstance(types, list) else [types]):
        return None
    low = definition.get("minimum")
    high = definition.get("maximum")
    above = definition.get("exclusiveMinimum")
    below = definition.get("exclusiveMaximum")
    if isinstance(above, (int, float)):
        low = math.floor(above) + 1
    if isinstance(below, (int, float)):
        high = math.ceil(below) - 1
    if not (isinstance(low, (int, float)) and isinstance(high, (int, float))):
        return None
    first, last = math.ceil(low), math.floor(high)
    if last - first >= _MAX_VALUES:
        return None
    return list(range(first, last + 1))


def property_domains(schema: Mapping[str, Any] | None) -> dict[str, list[Any]]:
    """The values of each property of *schema* that has a short list of numbers.

    Raises:
        ValueError: if *schema* has no ``properties`` object.
    """
    if schema is None:
        return {}
    properties = schema.get("properties") if isinstance(schema, Mapping) else None
    if not isinstance(properties, Mapping):
        raise ValueError("A feature schema has a 'properties' object")
    domains: dict[str, list[Any]] = {}
    for name, definition in properties.items():
        if isinstance(definition, Mapping):
            values = _values(definition)
            if values is not None:
                domains[str(name)] = values
    return domains
