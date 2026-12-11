"""Flatten CartoSym nested-rule *cascades* into independent rules.

Shared by any codec whose target format has no cascade concept of its own
(SLD/SE's ``se:Rule``, MapLibre's flat ``layers`` list — a
``StylingRule`` here, unlike either, nests refinements). A
``StylingRule.nestedRules`` entry with a selector is a cascading refinement:
it applies only where its parent is selected, so its selector is AND-ed with
the parent's, and its symbolizer is a partial override merged onto the
parent's (CartoSym's ``alter`` mechanism, including indexed
``marker.elements[N]`` / ``label.elements[N]`` element overrides). A nested
rule **without** a selector is not a refinement at all: it is the same as
removing its curly brackets, so its symbolizer is merged into its parent's
(see :func:`_fold_selectorless`). Each subtree is pre-flattened here into
independent rules, each carrying the fully-merged selector and symbolizer,
parent before child (so a document-order-painting consumer — SE's
``se:Rule`` list — keeps the child on top).

A feature selected by a refinement must not also be drawn by its parent
(a target that draws every matching rule would stack the two), so the
parent's selector excludes the selectors of its refinements, see
:func:`_exclusion`. Two refinements that select the same feature are still
both drawn.
"""

from __future__ import annotations

import logging
from typing import Any

logger = logging.getLogger(__name__)

_GRAPHIC_CONTAINER_KEYS = ("marker", "label")


def flatten_cascade_rules(rule_dicts: list[dict[str, Any]]) -> list[dict[str, Any]]:
    """Flatten every cascade in *rule_dicts* (``StylingRule.to_dict()`` shape)."""
    out: list[dict[str, Any]] = []
    group = list(enumerate(rule_dicts))
    for position, rd in group:
        out.extend(
            _flatten(
                rd,
                parent_selector=None,
                parent_sym={},
                index=position,
                siblings=_pass_siblings(group, position),
            )
        )
    return out


def _and(a: Any | None, b: Any | None) -> Any | None:
    # a boolean selector: ``true`` selects everything, ``false`` nothing
    if a is False or b is False:
        return False
    if a is None or a is True:
        return b
    if b is None or b is True:
        return a
    return {"op": "and", "args": [a, b]}


def _carry_name(rule: dict[str, Any]) -> dict[str, Any]:
    return {"name": rule["name"]} if "name" in rule else {}


def _fold_selectorless(
    rule: dict[str, Any], sym: dict[str, Any]
) -> tuple[dict[str, Any], list[dict[str, Any]]]:
    """Merge *rule*'s selector-less nested rules into *sym*.

    A nested rule with an empty selector is the same as removing its curly
    brackets: it is not a true nested rule, its symbolizer simply overrides
    and merges with its parent's, and its own nested rules become the
    parent's. Returns the merged symbolizer and the nested rules left to
    flatten as refinements, in document order.
    """
    remaining: list[dict[str, Any]] = []
    for child in rule.get("nestedRules") or []:
        if child.get("selector") is None:
            sym, rest = _fold_selectorless(
                child, _deep_merge(sym, child.get("symbolizer") or {})
            )
            remaining.extend(rest)
        else:
            remaining.append(child)
    return sym, remaining


def _flatten(
    rule: dict[str, Any],
    parent_selector: Any | None,
    parent_sym: dict[str, Any],
    index: int = 0,
    siblings: list[tuple[int, dict[str, Any]]] | None = None,
) -> list[dict[str, Any]]:
    """Flatten *rule* and its refinements.

    *siblings* are the other rules of the same level, with their position, that
    a rule testing a pass has to be combined with (see :func:`_pass_variants`).
    """
    own_sym = rule.get("symbolizer") or {}
    merged_sym, refinements = _fold_selectorless(rule, _deep_merge(parent_sym, own_sym))
    merged_sel = _and(parent_selector, rule.get("selector"))
    if merged_sel is False:
        return []  # a rule that selects nothing, with its nested rules
    if merged_sel is True:
        merged_sel = None

    variants = _pass_variants(
        rule, parent_selector, parent_sym, merged_sel, merged_sym, index, siblings
    )
    result: list[dict[str, Any]] = []
    for variant_sel, variant_sym in variants:
        # nothing to exclude from a rule that draws nothing itself
        excluded = (
            _exclusion([c.get("selector") for c in refinements])
            if variant_sym
            else None
        )
        own = _and(variant_sel, excluded) if excluded is not None else variant_sel

        node = _carry_name(rule)
        if own is not None:
            node["selector"] = own
        if variant_sym:
            node["symbolizer"] = variant_sym
        result.append(node)
        group = list(enumerate(refinements))
        for position, child in group:
            result.extend(
                _flatten(
                    child,
                    variant_sel,
                    variant_sym,
                    position,
                    _pass_siblings(group, position),
                )
            )
    return result


def _tests_pass(expr: Any) -> bool:
    """Whether *expr* (a selector) refers to ``viz.pass`` or ``feature.pass``."""
    if isinstance(expr, dict):
        if expr.get("sysId") in ("viz.pass", "feature.pass"):
            return True
        return any(_tests_pass(v) for v in expr.values())
    if isinstance(expr, list):
        return any(_tests_pass(v) for v in expr)
    return False


def _pass_siblings(
    group: list[tuple[int, dict[str, Any]]], position: int
) -> list[tuple[int, dict[str, Any]]]:
    """The rules of *group* that a pass rule at *position* is combined with.

    Those are the other rules that have a selector which does not refer to a
    pass nor to another system identifier (a scale is a rule bound, not a filter).
    """
    return [
        (i, rule)
        for i, rule in group
        if i != position
        and isinstance(rule.get("selector"), dict)
        and not _uses_sysid(rule["selector"])
    ]


_MAX_PASS_COMPANIONS = 8


def _companions(
    siblings: list[tuple[int, dict[str, Any]]], rule_selector: Any
) -> list[tuple[tuple[int, ...], Any, dict[str, Any]]]:
    """The rules, nested ones included, that a pass rule is combined with.

    Each is ``(order, selector, symbolizer)``: the selector is the rule's own
    one, joined with its parents', and the symbolizer is the rule's own only,
    because its parent is a companion of its own. The order is the document
    order. Rules without a symbolizer, or limited to another data layer, add
    nothing and are left out.
    """
    found: list[tuple[tuple[int, ...], Any, dict[str, Any]]] = []

    def visit(rule: dict[str, Any], selector: Any, order: tuple[int, ...]) -> None:
        sym, nested = _fold_selectorless(rule, rule.get("symbolizer") or {})
        if sym:
            found.append((order, selector, sym))
        for k, child in enumerate(nested):
            child_sel = child.get("selector")
            if isinstance(child_sel, dict) and not _uses_sysid(child_sel):
                visit(child, _and(selector, child_sel), (*order, k))

    for position, sibling in siblings:
        if _may_overlap(rule_selector, sibling["selector"]):
            visit(sibling, sibling["selector"], (position,))
    return found


def _pass_variants(
    rule: dict[str, Any],
    parent_selector: Any | None,
    parent_sym: dict[str, Any],
    merged_sel: Any | None,
    merged_sym: dict[str, Any],
    index: int,
    siblings: list[tuple[int, dict[str, Any]]] | None,
) -> list[tuple[Any | None, dict[str, Any]]]:
    """The (selector, symbolizer) pairs a rule is drawn with.

    In a pass, the Symbolizer of a feature results from every rule that selects
    it, not only from the parents of the rule that tests the pass. A rule that
    tests ``viz.pass`` or ``feature.pass`` is therefore drawn once for each
    combination of the other rules (their nested rules included) that select
    the same feature, with the symbolizers merged in document order, and once
    where none of them does.
    """
    base = [(merged_sel, merged_sym)]
    if not siblings or not _tests_pass(rule.get("selector")):
        return base
    companions = _companions(siblings, rule.get("selector"))
    if not companions:
        return base
    if len(companions) > _MAX_PASS_COMPANIONS:
        logger.warning(
            "A rule testing a pass has %d overlapping sibling rules: only the "
            "first %d are combined with it.",
            len(companions),
            _MAX_PASS_COMPANIONS,
        )
        companions = companions[:_MAX_PASS_COMPANIONS]
    own, _ = _fold_selectorless(rule, rule.get("symbolizer") or {})
    variants: list[tuple[Any | None, dict[str, Any]]] = []
    orders = {c[0] for c in companions}
    for mask in range(1, 1 << len(companions)):
        chosen = [c for i, c in enumerate(companions) if mask >> i & 1]
        taken = {c[0] for c in chosen}
        # a nested rule applies only where its parent does
        if any(len(o) > 1 and o[:-1] in orders and o[:-1] not in taken for o in taken):
            continue
        # the selector of a nested rule already holds its parent's
        leaves = [c for c in chosen if not any(o[:-1] == c[0] for o in taken)]
        left = [
            c[1]
            for c in companions
            if c[0] not in taken and not (len(c[0]) > 1 and c[0][:-1] not in taken)
        ]
        selector = merged_sel
        for _, sel, _ in leaves:
            selector = _and(selector, sel)
        rest = _exclusion(left)
        if rest is not None:
            selector = _and(selector, rest)
        if selector is False:
            continue
        parts = sorted([*((c[0], c[2]) for c in chosen), ((index,), own)])
        sym = parent_sym
        for _, part in parts:
            sym = _deep_merge(sym, part)
        variants.append((selector, sym))
    top = [c[1] for c in companions if len(c[0]) == 1 or c[0][:-1] not in orders]
    rest = _exclusion(top)
    none_sel = _and(merged_sel, rest) if rest is not None else merged_sel
    return [*variants, (none_sel, merged_sym)]


def _data_layer_ids(expr: Any) -> set[Any]:
    """The data layers a selector is limited to (``dataLayer.id = 'x'``), if any."""
    if not isinstance(expr, dict):
        return set()
    if expr.get("op") == "and":
        found: set[Any] = set()
        for arg in expr.get("args", []):
            found |= _data_layer_ids(arg)
        return found
    args = expr.get("args")
    if (
        expr.get("op") == "="
        and isinstance(args, list)
        and len(args) == 2
        and isinstance(args[0], dict)
        and args[0].get("sysId") == "dataLayer.id"
        and isinstance(args[1], str)
    ):
        return {args[1]}
    return set()


def _may_overlap(a: Any, b: Any) -> bool:
    """False when two selectors are limited to different data layers."""
    ids_a, ids_b = _data_layer_ids(a), _data_layer_ids(b)
    return not (ids_a and ids_b and ids_a.isdisjoint(ids_b))


def _uses_sysid(expr: Any) -> bool:
    """Whether *expr* (a selector) reads a system identifier (a pass, a scale…)."""
    if isinstance(expr, dict):
        return "sysId" in expr or any(_uses_sysid(v) for v in expr.values())
    if isinstance(expr, list):
        return any(_uses_sysid(v) for v in expr)
    return False


def _exclusion(selectors: list[Any]) -> Any | None:
    """Selector that is false where one of the refinement *selectors* holds.

    Refinements that test a system identifier are left out: ``viz.pass`` and
    ``feature.pass`` refinements are stacked on purpose, and a scale
    denominator is written as a rule bound, not as a filter.
    """
    terms = [sel for sel in selectors if isinstance(sel, dict) and not _uses_sysid(sel)]
    if not terms:
        return None
    any_of = terms[0] if len(terms) == 1 else {"op": "or", "args": terms}
    return {"op": "not", "args": [any_of]}


# ---------------------------------------------------------------------------
# Symbolizer deep-merge
# ---------------------------------------------------------------------------


def _deep_merge(base: Any, override: Any) -> Any:
    """Deep-merge two symbolizer dicts; *override* wins on scalar clashes.

    ``marker``/``label`` containers are merged with element-list awareness
    so an indexed ``{"index": N, "value": ...}`` override replaces one
    element of the inherited list rather than clobbering the whole list.
    """
    if not isinstance(base, dict) or not isinstance(override, dict):
        return override
    out = dict(base)
    for key, value in override.items():
        if (
            key in _GRAPHIC_CONTAINER_KEYS
            and isinstance(out.get(key), dict)
            and isinstance(value, dict)
        ):
            out[key] = _merge_graphic_container(out[key], value)
        elif isinstance(out.get(key), dict) and isinstance(value, dict):
            out[key] = _deep_merge(out[key], value)
        else:
            out[key] = value
    return out


def _merge_graphic_container(base: dict[str, Any], override: dict[str, Any]) -> dict:
    """Merge two ``marker``/``label`` dicts, resolving element overrides."""
    out: dict[str, Any] = _deep_merge(
        {k: v for k, v in base.items() if k != "elements"},
        {k: v for k, v in override.items() if k not in ("elements", "alter")},
    )
    merged_elements = _merge_elements(base.get("elements"), override.get("elements"))
    if merged_elements is not None:
        out["elements"] = merged_elements
    return out


def _merge_elements(base_elements: Any, override_elements: Any) -> Any:
    """Apply *override_elements* onto *base_elements*.

    Supported override shapes:

    * ``None`` -> keep the inherited list unchanged
    * ``{"index": N, "value": G}`` (or a list of them) -> replace element N
      of the inherited list; only ``index == length`` adds an element (after
      the last one), a larger index is ignored with a warning
    * anything else (a plain list of graphics) -> full replacement
    """
    if override_elements is None:
        return base_elements

    indexed = override_elements
    if isinstance(indexed, dict) and "index" in indexed and "value" in indexed:
        indexed = [indexed]
    if (
        isinstance(indexed, list)
        and indexed
        and all(isinstance(e, dict) and "index" in e and "value" in e for e in indexed)
    ):
        merged = list(base_elements) if isinstance(base_elements, list) else []
        for entry in indexed:
            idx = entry["index"]
            if idx < len(merged):
                merged[idx] = entry["value"]
            elif idx == len(merged):  # the element right after the last one
                merged.append(entry["value"])
            else:
                logger.warning(
                    "element update at index %s ignored: the array has %d "
                    "element(s) and only index %d adds one",
                    idx,
                    len(merged),
                    len(merged),
                )
        return merged

    return override_elements
