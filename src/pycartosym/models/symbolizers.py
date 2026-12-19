"""Symbolizer models for CartoSym.

Based on the JSON Schema definitions for symbolizer, fill, stroke, marker, label, etc.
"""

from __future__ import annotations

import re
from typing import Annotated, Any

from pydantic import (
    AfterValidator,
    AliasChoices,
    ConfigDict,
    Field,
    PrivateAttr,
    field_validator,
    model_serializer,
    model_validator,
)

from ..cql2.model import BoolExpression, NumericExpression
from .base import AlterMixin, BaseCartoSymModel, CommentMixin
from .types import (
    FlexibleAngle,
    FlexibleColor,
    FlexibleNumber,
    FlexibleOpacity,
    FlexibleSize,
    UnitType,
    UnitValue,
)
from .value_expressions import PropertyRef, ValueExpression, VariableRef

# A vendor-extension property on a symbolizer, per the conceptual model's
# generic vendor-extension mechanism: a symbolizer property named
# ``vendor.<vendorName>.<propertyName>``, any datatype, that consumers
# ignore when they do not understand it. Used to carry e.g. GeoServer
# ``<VendorOption>`` values losslessly through CS-JSON.
_VENDOR_KEY_RE = re.compile(r"^vendor\.[A-Za-z0-9_-]+\.[A-Za-z0-9_.-]+$")


_UNIT_NAMES = {u.value for u in UnitType} | {"inch"}  # `inch`: CartoSym-CSS spelling


def parse_flexible_unit_value(v):
    """Coerce a ``{unit: value}`` dict into a :class:`UnitValue`.

    Only for an actual unit key (``{"px": 2.0}``) — a one-key expression
    dict like ``{"sysId": "viz.sd"}`` or ``{"property": "x"}`` has the same
    shape and must be left alone, not misread as value=``"viz.sd"``,
    unit=``"sysId"``.
    """
    if isinstance(v, dict) and len(v) == 1:
        unit, value = next(iter(v.items()))
        if unit in _UNIT_NAMES:
            return UnitValue(value=value, unit=unit)
    return v


def _validate_flexible_unit(cls, v):
    """Coerce a ``{unit: value}`` dict on a unit-typed field before validation.

    Shared body for the several ``field_validator``s below that only ever
    delegated to :func:`parse_flexible_unit_value` — assigned per-class as
    ``field_validator(<field names>, mode="before")(_validate_flexible_unit)``
    since the field names differ per class but the logic doesn't.
    """
    return parse_flexible_unit_value(v)


def _coerce_numeric_str(v: str):
    """Convert a numeric string to int/float, leaving it as-is if it isn't one."""
    try:
        return int(v)
    except ValueError:
        try:
            return float(v)
        except ValueError:
            return v


_IDENTIFIER_RE = re.compile(r"^[A-Za-z_][A-Za-z0-9_.]*$")


def _coerce_axis_value(v: str):
    """Coerce one ``UnitPoint`` coordinate token: a number or a property ref.

    A bare property-name identifier (e.g. ``sd`` in ``position: sd 3``)
    becomes a ``PropertyRef`` dict — arithmetic/system-identifier
    coordinates are out of scope here (see
    ``models/value_expressions.py``'s ``PropertyRef``): the CSCSS grammar
    treats a ``UnitPoint``'s two coordinates as one opaque two-token text
    blob rather than two independent expression trees, so there is no
    per-axis ANTLR context to parse a full sub-expression from, unlike a
    scalar property like ``stroke.width``.
    """
    numeric = _coerce_numeric_str(v)
    if not isinstance(numeric, str):
        return numeric
    if _IDENTIFIER_RE.match(v):
        return {"property": v}
    return v


class Fill(BaseCartoSymModel, AlterMixin):
    """Fill symbolizer for polygons and areas.

    Based on the 'fill' definition in the JSON schema.
    Can be either an expression reference or a fill object.
    """

    color: FlexibleColor | None = Field(None, description="Fill color")
    opacity: FlexibleOpacity | None = Field(None, description="Fill opacity (0.0-1.0)")

    # Pattern fills
    pattern: Graphic | None = Field(None, description="Fill pattern graphic")
    hatch: Hatch | None = Field(None, description="Hatch pattern")
    random_dots: RandomDots | None = Field(
        None, alias="randomDots", description="Density random dot fill"
    )
    stipple: Stipple | None = Field(None, description="Stipple bitmask or name")


class Hatch(BaseCartoSymModel, AlterMixin):
    """Hatch pattern for fills."""

    # FlexibleSize (not plain UnitValue | str | float) so a numeric
    # expression can round-trip through CS-JSON's numericExpression, per
    # OGC issue #115 — same rationale as Stroke.width.
    width: FlexibleSize | None = Field(None, description="Hatch line width")
    angle: FlexibleAngle | None = Field(None, description="Hatch angle")
    distance: FlexibleSize | None = Field(
        None, description="Distance between hatch lines"
    )

    validate_unit_fields = field_validator("width", "distance", mode="before")(
        _validate_flexible_unit
    )


class RandomDots(BaseCartoSymModel, AlterMixin):
    """Density random dot fill: dots placed at random over the area."""

    density: Any | None = Field(
        None, description="Fraction of the area covered by the dots (0 to 1)"
    )


STIPPLE_NAMES = ("faint", "light", "medium", "dense", "heavy", "veryHeavy")


def _validate_stipple(v: Any) -> Any:
    """A stipple: 32 rows of a 32 x 32 bitmask, a name or an expression."""
    if isinstance(v, str) and v in STIPPLE_NAMES:
        return v
    if isinstance(v, list):
        if len(v) != 32 or not all(
            isinstance(row, int) and not isinstance(row, bool) and 0 <= row < 2**32
            for row in v
        ):
            raise ValueError(
                "a stipple bitmask is 32 integers between 0 and 4294967295"
            )
        return v
    if isinstance(v, dict) and ("op" in v or "property" in v or "sysId" in v):
        return v  # an expression
    raise ValueError(
        f"a stipple is a bitmask of 32 integers or one of {', '.join(STIPPLE_NAMES)}"
    )


# A stipple: the 32 rows of a 32 x 32 bitmask, a name, or an expression.
Stipple = Annotated[Any, AfterValidator(_validate_stipple)]


class StrokeStyling(BaseCartoSymModel, AlterMixin):
    """Basic stroke styling properties."""

    color: FlexibleColor | None = Field(None, description="Stroke color")
    opacity: FlexibleOpacity | None = Field(
        None, description="Stroke opacity (0.0-1.0)"
    )
    width: UnitValue | str | float | None = Field(None, description="Stroke width")
    cap: str | None = Field(None, description="Stroke line cap")

    validate_width = field_validator("width", mode="before")(_validate_flexible_unit)


class Stroke(BaseCartoSymModel, AlterMixin):
    """Stroke symbolizer for lines and outlines.

    Based on the 'stroke' definition in the JSON schema.
    """

    # Basic stroke properties
    color: FlexibleColor | None = Field(None, description="Stroke color")
    opacity: FlexibleOpacity | None = Field(
        None, description="Stroke opacity (0.0-1.0)"
    )
    # FlexibleSize (not the plain UnitValue | str | float of StrokeStyling's
    # own width) so a numeric expression — e.g. {"op": "/", "args":
    # [{"sysId": "viz.sd"}, 1000]} for stroke.width: viz.sd / 1000 — can
    # round-trip through CS-JSON's numericExpression, per OGC issue #115.
    width: FlexibleSize | None = Field(None, description="Stroke width")

    # Extended stroke properties
    casing: StrokeStyling | None = Field(None, description="Stroke casing")
    # `center` is the name in the specification text, UML and schema, and is
    # the one written; `centerLine` (the name of earlier schema versions and
    # pycartosym releases up to 0.6.7) is still read.
    center_line: StrokeStyling | None = Field(
        None,
        validation_alias=AliasChoices("center", "centerLine", "center_line"),
        serialization_alias="center",
        description="Center line styling",
    )
    dash_pattern: list[int | UnitValue] | dict[str, int] | None = Field(
        None,
        alias="dashPattern",
        description=(
            "Dash pattern: array of lengths (integers are pixels, or a unit "
            "value), or an indexed cascade override {index, value}"
        ),
    )
    dash_offset: FlexibleSize | None = Field(
        None, alias="dashOffset", description="Distance into the dash pattern"
    )

    pattern: Graphic | None = Field(None, description="Stroke pattern graphic")
    pattern_gap: FlexibleSize | None = Field(
        None,
        alias="patternGap",
        description="Gap between instances of the pattern graphic",
    )
    pattern_initial_gap: FlexibleSize | None = Field(
        None,
        alias="patternInitialGap",
        description="Initial gap before the first pattern graphic",
    )

    # Part 2 ("shapes") extension: line ends/corners — { butt, round,
    # square } / { miter, round, bevel } respectively.
    cap: str | None = Field(None, description="Stroke line cap")
    join: str | None = Field(None, description="Stroke line join")

    validate_width = field_validator("width", mode="before")(_validate_flexible_unit)
    validate_gaps = field_validator(
        "pattern_gap", "pattern_initial_gap", "dash_offset", mode="before"
    )(_validate_flexible_unit)

    @field_validator("dash_pattern", mode="before")
    @classmethod
    def _unit_dash_lengths(cls, v):
        """Read each ``{unit: value}`` item of a dash array as a UnitValue."""
        if isinstance(v, list):
            return [parse_flexible_unit_value(item) for item in v]
        return v


def indexed_element_updates(elements: Any) -> list[dict[str, Any]] | None:
    """The ``{index, value}`` updates held by *elements*, or ``None`` if none.

    CartoSym-JSON writes the updates as an array; the lone object form is
    still read.
    """
    if isinstance(elements, dict) and "index" in elements and "value" in elements:
        return [elements]
    if (
        isinstance(elements, list)
        and elements
        and all(isinstance(e, dict) and "index" in e and "value" in e for e in elements)
    ):
        return elements
    return None


class MarkerPlacement(BaseCartoSymModel):
    """Where a marker is drawn (``at``); ``[points]`` when absent."""

    at: list[str] | None = Field(
        None,
        description=(
            "Where the marker is drawn: points, vertices, interior, first, "
            "last, centroids"
        ),
    )

    @model_serializer(mode="wrap")
    def _keep_explicit_null(self, handler: Any) -> dict[str, Any]:
        """Keep an explicit ``at: null``, which places the marker nowhere.

        ``exclude_none=True`` drops it, but an absent ``at`` draws the marker at
        the points; ``model_fields_set`` tells the two apart.
        """
        data: dict[str, Any] = handler(self)
        if "at" in self.model_fields_set and self.at is None:
            data["at"] = None
        return data


class Marker(BaseCartoSymModel):
    """Marker symbolizer for points.

    Based on the 'marker' definition (multiGraphic) in the JSON schema.
    """

    # Enhanced with proper structure
    alter: bool | None = Field(None, description="Alter behavior flag")
    position: UnitPoint | None = Field(None, description="Marker position")
    opacity: FlexibleOpacity | None = Field(None, description="Marker opacity")
    font: Font | None = Field(None, description="Font of the Text elements")
    elements: Any | None = Field(
        None,
        description=(
            "Graphic elements in marker (list), or a list of indexed updates "
            "{index, value}"
        ),
    )

    @field_validator("elements", mode="before")
    def ensure_elements_list(cls, v):
        """Normalise ``elements`` to a list, preserving an indexed override dict."""
        # An indexed update {"index": N, "value": graphic} is kept; the lone
        # object is read as a one-entry array, the form CartoSym-JSON has.
        if isinstance(v, dict) and "index" in v and "value" in v:
            return [v]
        # Accept dicts like {"value": ...} without index and convert to list
        if isinstance(v, dict) and "value" in v:
            return [v["value"]]
        if isinstance(v, dict):
            # If dict is a single graphic, wrap in list
            return [v]
        if not isinstance(v, list) and v is not None:
            return [v]
        return v

    placement: MarkerPlacement | None = Field(
        None, description="Where the marker is drawn"
    )

    # Set by the CartoSym-CSS reader for an explicit ``marker: { }``: the empty
    # object is not the same as no marker (it replaces an inherited one with
    # the default), and it carries no field that could record the difference.
    _explicit_empty: bool = PrivateAttr(default=False)


class Label(BaseCartoSymModel):
    """Label symbolizer for text labels.

    Based on the 'label' definition in the JSON schema.
    Extends multiGraphic with label placement.
    """

    # Enhanced with proper structure
    alter: bool | None = Field(None, description="Alter behavior flag")
    position: UnitPoint | None = Field(None, description="Label position")
    opacity: FlexibleOpacity | None = Field(None, description="Label opacity")
    font: Font | None = Field(None, description="Font of the Text elements")
    elements: list[Graphic] | None = Field(
        None, description="Graphic elements in label"
    )
    placement: LabelPlacement | None = Field(
        None, description="Label placement configuration"
    )

    @field_validator("elements", mode="before")
    def ensure_elements_list(cls, v):
        """Normalise ``elements`` to a list of graphic dicts."""
        if isinstance(v, dict) and "value" in v:
            return [v["value"]]
        if isinstance(v, dict):
            return [v]
        if not isinstance(v, list) and v is not None:
            return [v]
        return v

    # Same purpose as ``Marker._explicit_empty``, for ``label: { }``.
    _explicit_empty: bool = PrivateAttr(default=False)


# Graphic system classes
class UnitPoint(BaseCartoSymModel):
    """Point with unit values: [x, y], {x: value, y: value}, or "x y"."""

    x: UnitValue | str | float | PropertyRef
    y: UnitValue | str | float | PropertyRef

    validate_axis_unit = field_validator("x", "y", mode="before")(
        _validate_flexible_unit
    )

    @model_validator(mode="before")
    @classmethod
    def parse_unit_point(cls, v):
        """Accept a bare ``"x y"`` string or ``[x, y]`` list as well as ``{x, y}``."""
        # Accept a bare "x y" string (as written by the CSCSS writer, e.g.
        # for `position`) or a [x, y] list, in addition to the normal
        # {x: ..., y: ...} dict form.
        if isinstance(v, str):
            parts = v.strip().split()
            if len(parts) == 2:
                return {
                    "x": _coerce_axis_value(parts[0]),
                    "y": _coerce_axis_value(parts[1]),
                }
        elif isinstance(v, (list, tuple)) and len(v) == 2:
            return {"x": v[0], "y": v[1]}
        return v


class Resource(BaseCartoSymModel):
    """Resource reference (file, URL, etc.)."""

    url: str | None = Field(None, description="Resource URL")
    path: str | None = Field(None, description="File path")
    id: str | None = Field(None, description="Resource ID")
    type: str | None = Field(None, description="MIME type")
    ext: str | None = Field(None, description="File extension")
    sprite: str | None = Field(None, description="Icon atlas sprite id")

    @model_validator(mode="before")
    @classmethod
    def _uri_is_url(cls, data: Any) -> Any:
        """Read the former ``uri`` property as ``url``."""
        if isinstance(data, dict) and "uri" in data:
            data = dict(data)
            uri = data.pop("uri")
            data.setdefault("url", uri)
        return data


class Font(BaseCartoSymModel, AlterMixin):
    """Font specification.

    ``color``/``opacity``/``outline`` were missing here relative to the
    CartoSym-JSON schema's own ``font`` definition — harmless in practice
    only because ``Marker.elements``/``Label.elements`` (typed ``Any``)
    never actually validates a ``Text`` element's nested ``font`` through
    this class (it stays a raw dict, read via ``_g()`` in
    ``codecs/sld/_symbolizer.py::_build_text_symbolizer``), but a real
    trap for any future caller that does construct/validate a proper
    ``Font``/``TextGraphic`` instance directly.
    """

    face: str | None = Field(None, description="Font family name")
    size: FlexibleSize | None = Field(None, description="Font size")
    bold: bool | None = Field(None, description="Bold weight")
    italic: bool | None = Field(None, description="Italic style")
    underline: bool | None = Field(None, description="Underline decoration")
    color: FlexibleColor | None = Field(None, description="Font color")
    opacity: FlexibleOpacity | None = Field(None, description="Font opacity")
    outline: FontOutline | None = Field(None, description="Font outline (halo)")

    validate_size = field_validator("size", mode="before")(_validate_flexible_unit)


class FontOutline(BaseCartoSymModel):
    """Font outline styling."""

    color: FlexibleColor | None = Field(None, description="Outline color")
    size: FlexibleSize | None = Field(None, description="Outline size")
    opacity: FlexibleOpacity | None = Field(None, description="Outline opacity")

    validate_size = field_validator("size", mode="before")(_validate_flexible_unit)


class TextAlignment(BaseCartoSymModel):
    """Text alignment configuration."""

    # `horizontal`/`vertical` are the names in the schema and are the ones
    # written; `hAlignment`/`vAlignment` (earlier schema versions and pycartosym
    # releases up to 0.9.0) are still read.
    h_alignment: str | None = Field(
        None,
        validation_alias=AliasChoices("horizontal", "hAlignment", "h_alignment"),
        serialization_alias="horizontal",
        description="Horizontal alignment: left, center, right",
    )
    v_alignment: str | None = Field(
        None,
        validation_alias=AliasChoices("vertical", "vAlignment", "v_alignment"),
        serialization_alias="vertical",
        description="Vertical alignment: top, middle, bottom",
    )
    alter: bool | None = Field(None, description="Alter behavior flag")


class LabelPlacement(BaseCartoSymModel):
    """Label placement configuration."""

    placement_type: str | None = Field(
        None, alias="type", description="Placement algorithm type"
    )
    priority: FlexibleNumber | None = Field(None, description="Label priority")
    min_spacing: FlexibleSize | None = Field(
        None, alias="minSpacing", description="Minimum spacing"
    )
    max_spacing: FlexibleSize | None = Field(
        None, alias="maxSpacing", description="Maximum spacing"
    )
    curves_with_line: bool | dict[str, Any] | None = Field(
        None,
        alias="curvesWithLine",
        description="Whether a label follows the curves of its line (default true)",
    )
    alternate: bool | dict[str, Any] | None = Field(
        None,
        description="Whether labels alternate on both sides of a line (default false)",
    )

    validate_spacing_fields = field_validator(
        "min_spacing", "max_spacing", mode="before"
    )(_validate_flexible_unit)


# Abstract base for graphics
class Transform2D(BaseCartoSymModel, AlterMixin):
    """2D graphic transform (Part 2 ``transform2D``).

    Only ``orientation`` is wired into any codec today (SLD/SE
    ``se:Rotation``, issue #89). ``scaling`` is accepted for schema
    fidelity but left untyped: Part 2's own ``scale2D`` definition isn't
    even vendored in this project's schema subset, so there's nothing
    more precise to model yet.
    """

    orientation: FlexibleAngle | None = Field(None, description="Rotation angle")
    scaling: Any | None = Field(None, description="2D scale factor")
    translation: UnitPoint | None = Field(None, description="2D translation offset")


class AbstractGraphic(BaseCartoSymModel, AlterMixin):
    """Base class for all graphic elements."""

    position: UnitPoint | None = Field(None, description="Graphic position")
    opacity: FlexibleOpacity | None = Field(None, description="Graphic opacity")
    transform: Transform2D | None = Field(
        None, description="2D transform (Part 2 abstractGraphic extension)"
    )

    @field_validator("position", mode="before")
    def validate_position(cls, v):
        """Accept a two-item ``[x, y]`` list for ``position``."""
        if isinstance(v, list) and len(v) == 2:
            return UnitPoint(x=v[0], y=v[1])
        return v


class Graphic(AbstractGraphic):
    """Base graphic element - can be Image, Text, Shape, etc."""

    type: str | None = Field(None, description="Graphic type: Image, Text, Shape, etc.")
    model_config = ConfigDict(extra="allow")


class ImageGraphic(Graphic):
    """Image graphic element."""

    type: str = Field("Image", description="Graphic type")
    image: Resource = Field(..., description="Image resource")
    hot_spot: UnitPoint | None = Field(
        None, alias="hotSpot", description="Hot spot position"
    )
    tint: FlexibleColor | None = Field(None, description="Tint color")
    black_tint: FlexibleColor | None = Field(
        None, alias="blackTint", description="Black tint color"
    )
    alpha_threshold: FlexibleOpacity | None = Field(
        None, alias="alphaThreshold", description="Alpha threshold"
    )
    model_config = ConfigDict(extra="allow")


class TextGraphic(Graphic):
    """Text graphic element."""

    type: str = Field("Text", description="Graphic type")
    text: str | Any = Field(
        ..., description="Text content or expression"
    )  # Should be characterExpression
    font: Font | None = Field(None, description="Font specification")
    alignment: TextAlignment | None = Field(None, description="Text alignment")


# Shape classes — the Part 2 ("shapes") extension of the conceptual model.
class ShapeOutline(BaseCartoSymModel, AlterMixin):
    """Outline of a shape graphic (Part 2 ``shapeOutline``).

    Distinct from :class:`Stroke`: a shape outline carries only
    ``thickness`` / ``opacity`` / ``color`` — no casing, centre line,
    dash pattern or pattern graphic.
    """

    thickness: FlexibleSize | None = Field(None, description="Outline thickness")
    opacity: FlexibleOpacity | None = Field(
        None, description="Outline opacity (0.0-1.0)"
    )
    color: FlexibleColor | None = Field(None, description="Outline color")

    validate_thickness = field_validator("thickness", mode="before")(
        _validate_flexible_unit
    )


class ShapeGraphic(Graphic):
    """Base class for shape graphics (Part 2 ``abstractShape``)."""

    type: str = Field("Shape", description="Graphic type")
    outline: ShapeOutline | None = Field(None, description="Shape outline")


class ClosedShape(ShapeGraphic):
    """A shape graphic that encloses an area, hence can be filled.

    Part 2 ``closedShape`` — adds ``fill`` to :class:`ShapeGraphic`.
    """

    fill: Fill | None = Field(None, description="Shape fill")


class CircleGraphic(ClosedShape):
    """Circle shape graphic (Part 2 ``circle``).

    A filled, outlined, sized circle: ``fill`` (from ``ClosedShape``),
    ``outline`` (from ``ShapeGraphic``) and ``radius``.
    """

    center: UnitPoint | None = Field(None, description="Circle centre")
    radius: FlexibleSize | None = Field(None, description="Circle radius")


class RectangleGraphic(ClosedShape):
    """Rectangle shape graphic."""

    width: FlexibleSize = Field(..., description="Rectangle width")
    height: FlexibleSize = Field(..., description="Rectangle height")

    validate_size_fields = field_validator("width", "height", mode="before")(
        _validate_flexible_unit
    )


class ArcGraphic(ShapeGraphic):
    """Open arc shape graphic (Part 2 ``arc``, from ``abstractArc``).

    Stroke-only (``outline`` from :class:`ShapeGraphic`, no fill) — an arc is
    an open curve, not an enclosed area.
    """

    type: str = Field("Arc", description="Graphic type")
    center: UnitPoint | None = Field(None, description="Arc centre")
    radius: FlexibleSize | None = Field(None, description="Arc radius")
    start_angle: FlexibleAngle | None = Field(
        None, alias="startAngle", description="Arc start angle"
    )
    delta_angle: FlexibleAngle | None = Field(
        None, alias="deltaAngle", description="Arc angular extent"
    )


class SectorArcGraphic(ClosedShape):
    """Pie-slice arc sector shape graphic (Part 2 ``sectorArc``).

    Same ``abstractArc`` geometry as :class:`ArcGraphic`, but a closed shape
    (``fill`` from :class:`ClosedShape`) — bounded by the two radii and the
    arc, unlike :class:`ChordArcGraphic`'s straight chord.
    """

    type: str = Field("SectorArc", description="Graphic type")
    center: UnitPoint | None = Field(None, description="Arc centre")
    radius: FlexibleSize | None = Field(None, description="Arc radius")
    start_angle: FlexibleAngle | None = Field(
        None, alias="startAngle", description="Arc start angle"
    )
    delta_angle: FlexibleAngle | None = Field(
        None, alias="deltaAngle", description="Arc angular extent"
    )


class ChordArcGraphic(ClosedShape):
    """Arc chord segment shape graphic (Part 2 ``chordArc``).

    Same ``abstractArc`` geometry as :class:`ArcGraphic`, but a closed shape
    (``fill`` from :class:`ClosedShape`) — bounded by the straight chord
    between the two endpoints, unlike :class:`SectorArcGraphic`'s two radii.
    """

    type: str = Field("ChordArc", description="Graphic type")
    center: UnitPoint | None = Field(None, description="Arc centre")
    radius: FlexibleSize | None = Field(None, description="Arc radius")
    start_angle: FlexibleAngle | None = Field(
        None, alias="startAngle", description="Arc start angle"
    )
    delta_angle: FlexibleAngle | None = Field(
        None, alias="deltaAngle", description="Arc angular extent"
    )


class ClosedPathGraphic(ClosedShape):
    """Closed, arbitrary polygon shape graphic (Part 2 ``closedPath``).

    A filled, outlined polygon defined by vertex ``nodes`` (``fill``/
    ``outline`` from :class:`ClosedShape`/:class:`ShapeGraphic`) — unlike
    :class:`CircleGraphic`/:class:`RectangleGraphic`, no dedicated
    CartoSym Part 2 class exists for a specific named shape, so this is
    the generic vessel (see ``codecs/sld/_symbolizer.py`` for the
    ``se:Mark wellKnownName`` marks it represents on the SLD/SE side).
    """

    type: str = Field("ClosedPath", description="Graphic type")
    nodes: list[UnitPoint] = Field(..., description="Path vertex nodes")


class ColorMap(BaseCartoSymModel):
    """Color mapping for raster/coverage data."""

    # Simplified for now - would contain color ramp definitions
    colors: list[FlexibleColor] | None = Field(None, description="Color ramp")
    values: list[NumericExpression] | None = Field(None, description="Value stops")


class OpacityMap(BaseCartoSymModel):
    """Opacity mapping for raster/coverage data."""

    # Simplified for now - would contain opacity ramp definitions
    opacities: list[FlexibleOpacity] | None = Field(None, description="Opacity ramp")
    values: list[NumericExpression] | None = Field(None, description="Value stops")


class HillShading(BaseCartoSymModel):
    """Hill shading configuration for elevation data."""

    azimuth: FlexibleAngle | None = Field(None, description="Light source azimuth")
    elevation: FlexibleAngle | None = Field(None, description="Light source elevation")
    factor: NumericExpression | None = Field(None, description="Shading factor")


# Enhanced Symbolizer with all JSON schema properties
class SymbolizerEnhanced(BaseCartoSymModel, CommentMixin):
    """Enhanced symbolizer with all properties from JSON schema."""

    # Basic properties
    visibility: BoolExpression | None = Field(None, description="Visibility condition")
    opacity: FlexibleOpacity | None = Field(None, description="Overall opacity")
    z_order: NumericExpression | None = Field(
        None, alias="zOrder", description="Z-order for layering"
    )

    # Vector symbolizers
    # A variable can hold a whole fill or stroke: ``stroke: @outline``.
    fill: Fill | VariableRef | None = Field(None, description="Fill symbolizer")
    stroke: Stroke | VariableRef | None = Field(None, description="Stroke symbolizer")
    # An expression (a property, a variable...) can stand for the whole marker.
    marker: Marker | ValueExpression | None = Field(
        None, description="Marker symbolizer"
    )
    label: Label | None = Field(None, description="Label symbolizer")

    # Raster/coverage symbolizers
    color_channels: FlexibleColor | None = Field(
        None, alias="colorChannels", description="RGB color channels"
    )
    alpha_channel: FlexibleOpacity | None = Field(
        None, alias="alphaChannel", description="Alpha channel"
    )
    single_channel: FlexibleOpacity | None = Field(
        None, alias="singleChannel", description="Single channel value"
    )
    color_map: ColorMap | None = Field(
        None, alias="colorMap", description="Color mapping"
    )
    opacity_map: OpacityMap | None = Field(
        None, alias="opacityMap", description="Opacity mapping"
    )

    # Elevation symbolizers
    hill_shading: HillShading | None = Field(
        None, alias="hillShading", description="Hill shading"
    )


class Symbolizer(BaseCartoSymModel, CommentMixin):
    """Main symbolizer containing all rendering properties.

    Based on the 'symbolizer' definition in the JSON schema.

    Extra keys are permitted only for vendor extensions — a property named
    ``vendor.<vendorName>.<propertyName>`` (see :data:`_VENDOR_KEY_RE`).
    Any other unknown key is rejected as a likely typo.
    """

    model_config = ConfigDict(extra="allow")

    # Core properties
    visibility: Any | None = Field(
        None, description="Visibility expression (temporary)"
    )
    opacity: Any | None = Field(
        None, description="Opacity value (temporary - will be zeroToOne)"
    )
    z_order: Any | None = Field(
        None,
        alias="zOrder",
        description="Z-order value (temporary - will be numericExpression)",
    )

    # Default font of the Text graphics of the marker and the label
    font: Font | None = Field(None, description="Font of the Text graphics")

    # Vector symbolizers
    # A variable can hold a whole fill or stroke: ``stroke: @outline``.
    fill: Fill | VariableRef | None = Field(None, description="Fill symbolizer")
    stroke: Stroke | VariableRef | None = Field(None, description="Stroke symbolizer")
    # An expression (a property, a variable...) can stand for the whole marker.
    marker: Marker | ValueExpression | None = Field(
        None, description="Marker symbolizer"
    )
    label: Label | None = Field(None, description="Label symbolizer")

    # Raster symbolizers
    color_channels: Any | None = Field(
        None,
        alias="colorChannels",
        description="Color channels (temporary - will be color0to1)",
    )
    alpha_channel: Any | None = Field(
        None,
        alias="alphaChannel",
        description="Alpha channel (temporary - will be zeroToOne)",
    )
    single_channel: Any | None = Field(
        None,
        alias="singleChannel",
        description="Single channel (temporary - will be zeroToOne)",
    )
    color_map: Any | None = Field(
        None, alias="colorMap", description="Color map (temporary)"
    )
    opacity_map: Any | None = Field(
        None, alias="opacityMap", description="Opacity map (temporary)"
    )
    hill_shading: Any | None = Field(
        None, alias="hillShading", description="Hill shading (temporary)"
    )

    @model_validator(mode="after")
    def _reject_non_vendor_extras(self) -> Symbolizer:
        """Allow only ``vendor.<name>.<prop>`` extension keys as extras."""
        for key in self.__pydantic_extra__ or {}:
            if not _VENDOR_KEY_RE.match(key):
                raise ValueError(
                    f"unknown symbolizer property {key!r}: only vendor "
                    "extensions named 'vendor.<vendorName>.<propertyName>' "
                    "are accepted as extra keys"
                )
        return self

    @model_serializer(mode="wrap")
    def _keep_explicit_null(self, handler: Any) -> dict[str, Any]:
        """Keep an explicit ``null`` for ``fill``, ``stroke``, ``marker``, ``label``.

        ``exclude_none=True`` drops every ``None``, but for these two
        properties an explicit ``null`` differs from an absent one: it removes
        the default Marker (or Label) instead of leaving it. ``model_fields_set``
        tells the two apart; the key goes back at its declared position.
        """
        data: dict[str, Any] = handler(self)
        explicit = [
            name
            for name in ("fill", "stroke", "marker", "label")
            if name in self.model_fields_set and getattr(self, name) is None
        ]
        if not explicit:
            return data
        ordered: dict[str, Any] = {}
        for name, info in type(self).model_fields.items():
            key = info.alias or name
            if key in data:
                ordered[key] = data[key]
            elif name in explicit:
                ordered[key] = None
        for key, value in data.items():
            ordered.setdefault(key, value)
        return ordered


# Enable forward references for nested types
Fill.model_rebuild()
Stroke.model_rebuild()
StrokeStyling.model_rebuild()
Font.model_rebuild()
Marker.model_rebuild()
Label.model_rebuild()
AbstractGraphic.model_rebuild()
ImageGraphic.model_rebuild()
TextGraphic.model_rebuild()
ShapeGraphic.model_rebuild()
ClosedShape.model_rebuild()
CircleGraphic.model_rebuild()
RectangleGraphic.model_rebuild()
ArcGraphic.model_rebuild()
SectorArcGraphic.model_rebuild()
ChordArcGraphic.model_rebuild()
