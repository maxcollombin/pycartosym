"""Core style and rule models for CartoSym.

Based on the JSON Schema definitions for style, stylingRule, and metadata.
"""

from __future__ import annotations

import logging
from typing import Any, Literal

from pydantic import Field, field_validator, model_validator

from .base import BaseCartoSymModel, CommentMixin

# Import symbolizers
from .symbolizers import Symbolizer
from .value_expressions import pointer_variable

logger = logging.getLogger(__name__)


def _references_by_name(node: Any, found: list[str]) -> Any:
    """Rewrite each former ``$ref`` pointer in *node* as ``{"variable": name}``.

    The names rewritten are added to *found*.
    """
    name = pointer_variable(node)
    if name is not None:
        found.append(name)
        return {"variable": name}
    if isinstance(node, dict):
        return {k: _references_by_name(v, found) for k, v in node.items()}
    if isinstance(node, list):
        return [_references_by_name(v, found) for v in node]
    return node


def _referenced_names(node: Any) -> set[str]:
    """Names of the variables referenced anywhere in *node*."""
    if isinstance(node, dict):
        if set(node) == {"variable"} and isinstance(node["variable"], str):
            return {node["variable"]}
        return set().union(*map(_referenced_names, node.values()))
    if isinstance(node, list):
        return set().union(*map(_referenced_names, node))
    return set()


class Metadata(BaseCartoSymModel, CommentMixin):
    """Metadata for a CartoSym style.

    Based on the 'metadata' definition in the JSON schema.
    """

    id: str | None = Field(None, description="Style identifier")
    title: str | None = Field(None, description="Style title")
    description: str | None = Field(None, description="Style description")
    authors: list[str] | None = Field(None, description="List of authors")
    keywords: list[str] | None = Field(None, description="Keywords for the style")
    geo_data_classes: list[str] | None = Field(
        None, alias="geoDataClasses", description="Geographic data classes (URIs)"
    )

    @model_validator(mode="before")
    @classmethod
    def _abstract_is_description(cls, data: Any) -> Any:
        """Read the retired ``abstract`` as ``description``.

        The specification has ``title`` and ``description`` only; the
        examples used to carry an ``abstract``. When both are given, the
        abstract follows the description on a new line.
        """
        if isinstance(data, dict) and "abstract" in data:
            data = dict(data)
            abstract = data.pop("abstract")
            description = data.get("description")
            if abstract is not None:
                data["description"] = (
                    abstract if description is None else f"{description}\n{abstract}"
                )
        return data

    @field_validator("keywords", mode="before")
    @classmethod
    def _split_keywords_string(cls, value: Any) -> Any:
        """Accept a comma-separated string, as CartoSym-CSS ``.keywords`` writes it."""
        if isinstance(value, str):
            return [kw.strip() for kw in value.split(",") if kw.strip()]
        return value


class StylingRule(BaseCartoSymModel, CommentMixin):
    """Individual styling rule with optional selector and symbolizer.

    Field order matters: Pydantic serializes in declaration order,
    so the JSON output follows: name → selector → symbolizer → nestedRules.
    """

    name: str | None = Field(
        None, description="Styling rule name (CSCSS ``.name``, ``se:Rule/se:Name``)"
    )
    selector: dict[str, Any] | list[str] | str | bool | None = Field(
        None,
        description="Selector expression (flexible - can be dict, list, or string)",
    )
    symbolizer: Symbolizer | dict[str, Any] | None = Field(
        None, description="Symbolizer for this rule"
    )
    nested_rules: list[StylingRule] | None = Field(
        None, alias="nestedRules", description="Nested rules within this rule"
    )

    @field_validator("symbolizer", mode="before")
    def ensure_symbolizer_model(cls, v):
        """Coerce a plain ``dict`` symbolizer into a :class:`Symbolizer`."""
        if isinstance(v, dict):
            return Symbolizer.from_dict(v)
        return v

    @model_validator(mode="after")
    def recursively_validate_nested_rules(self):
        """Coerce nested-rule dicts into :class:`StylingRule` models, recursively."""
        if self.nested_rules:
            for i, rule in enumerate(self.nested_rules):
                if isinstance(rule, dict):
                    self.nested_rules[i] = StylingRule.model_validate(rule)
        return self


class VariableOption(BaseCartoSymModel):
    """One of the values a control offers for a variable."""

    value: Any = Field(description="Value of the variable")
    title: str | None = Field(None, description="Title of the option")


class VariableControl(BaseCartoSymModel, CommentMixin):
    """The control an application can offer to override a variable.

    It does not set the value of the variable and plays no part in portrayal.
    """

    title: str | None = Field(None, description="Title of the control")
    description: str | None = Field(None, description="What the variable changes")
    minimum: float | int | None = None
    maximum: float | int | None = None
    step: float | int | None = Field(None, gt=0)
    options: list[VariableOption] | None = None
    override: Literal["user", "application"] | None = Field(
        None, description="Whom an override is meant for (a hint)"
    )


class Style(BaseCartoSymModel, CommentMixin):
    """Root CartoSym style definition."""

    include: str | list[str] | None = Field(
        None, alias="$include", description="Included style files"
    )
    metadata: Metadata | None = Field(None, description="Style metadata")
    styling_rules: list[StylingRule] = Field(
        ..., alias="stylingRules", description="List of styling rules"
    )
    variables: dict[str, Any] | None = Field(
        None,
        alias="$variables",
        description="Style variables: name -> value (a literal or an expression)",
    )
    variable_controls: dict[str, VariableControl] | None = Field(
        None,
        alias="$variableControls",
        description="Controls to override variables: variable name -> control",
    )

    @model_validator(mode="before")
    @classmethod
    def _read_pointer_references(cls, data: Any) -> Any:
        """Read the former ``$ref`` references to variables, with a warning."""
        found: list[str] = []
        data = _references_by_name(data, found)
        if found:
            logger.warning(
                'References {"$ref": "#/$variables/..."} are read as '
                '{"variable": name}, the form of the specification'
            )
        return data

    @model_validator(mode="after")
    def _no_variable_cycle(self) -> Style:
        """Reject a variable whose value references itself, even indirectly."""
        variables = self.variables or {}
        uses = {k: _referenced_names(v) & set(variables) for k, v in variables.items()}
        done: set[str] = set()

        def _visit(name: str, path: tuple[str, ...]) -> None:
            if name in path:
                cycle = " -> ".join((*path[path.index(name) :], name))
                raise ValueError(f"Variables reference themselves: {cycle}")
            if name not in done:
                for used in sorted(uses[name]):
                    _visit(used, (*path, name))
                done.add(name)

        for name in variables:
            _visit(name, ())
        return self

    @field_validator("variables", mode="before")
    @classmethod
    def _variables_from_legacy_list(cls, value: Any) -> Any:
        """Accept the pre-0.5 ``[{"name": ..., "value": ...}]`` list form."""
        if isinstance(value, list):
            return {
                (v["name"] if isinstance(v, dict) else v.name): (
                    v["value"] if isinstance(v, dict) else v.value
                )
                for v in value
            }
        return value

    def resolve_variables(self) -> Style:
        """Return a copy with every reference to a variable replaced by its value.

        For consumers (renderers, SLD, MapLibre) that have no notion of
        variables. The copy has no ``$variables``
        nor ``$variableControls``.
        """
        if not self.variables:
            return self
        variables = self.variables

        def _resolve(node: Any) -> Any:
            if isinstance(node, dict):
                name = node.get("variable") if set(node) == {"variable"} else None
                if name in variables:  # others come from an included file
                    return _resolve(variables[name])
                return {k: _resolve(v) for k, v in node.items()}
            if isinstance(node, list):
                return [_resolve(v) for v in node]
            return node

        data = _resolve(self.model_dump(exclude_none=True))
        data.pop("$variables", None)
        data.pop("$variableControls", None)
        return type(self).model_validate(data)


# Enable forward references
StylingRule.model_rebuild()
