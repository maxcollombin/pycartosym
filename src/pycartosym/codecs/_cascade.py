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

import itertools
import logging
import math
from collections.abc import Mapping, Sequence
from typing import Any

logger = logging.getLogger(__name__)

_GRAPHIC_CONTAINER_KEYS = ("marker", "label")


def flatten_cascade_rules(
    rule_dicts: list[dict[str, Any]],
    only: int | None = None,
    domains: Mapping[str, Sequence[Any]] | None = None,
    by_property: bool = False,
) -> list[dict[str, Any]]:
    """Flatten every cascade in *rule_dicts* (``StylingRule.to_dict()`` shape).

    With *only*, the position of one rule, just that rule is flattened; the
    others are still those a rule testing a pass is combined with.

    *domains* are the values that properties can take, by property name: a pass
    that depends on a property (``[viz.pass = 2 * level + 1]``) is only known
    for those.

    With *by_property*, for a target whose properties can depend on the data, a
    part that has more combinations than are drawn is one rule whose ``cases``
    member gives, for each property, the ``(selector, value)`` pairs to try in
    order; its symbolizer holds the values used when none applies.

    The rules of one data layer are resolved together when a rule tests a pass
    or when nested rules can select the same feature (see :func:`_resolve`); the
    result is written for the first of them. The other rules are flattened one
    by one.
    """
    groups: dict[Any, list[tuple[int, dict[str, Any]]]] = {}
    for position, rd in enumerate(rule_dicts):
        ids = _data_layer_ids(rd.get("selector"))
        # the rules that are not limited to a data layer apply together
        key = next(iter(ids)) if len(ids) == 1 else None
        groups.setdefault(key, []).append((position, rd))
    resolved: dict[int, list[dict[str, Any]] | None] = {}
    for members in groups.values():
        nodes = _resolve(members, domains, by_property)
        for position, _ in members:
            resolved[position] = nodes if position == members[0][0] else []
        if nodes is None:
            for position, _ in members:
                resolved[position] = None
    out: list[dict[str, Any]] = []
    for position, rd in enumerate(rule_dicts):
        if only is not None and only != position:
            continue
        nodes = resolved[position]
        if nodes is None:
            out.extend(_flatten(rd, None, {}, (position,), rule_dicts, ()))
        else:
            out.extend(nodes)
    return out


_PASS_IDS = {"viz.pass": 1, "feature.pass": 2}
# the values of the properties of one formula, combined
_MAX_EVALUATIONS = 1000
_SCALE = "viz.sd"
_FLIP = {"<": ">", "<=": ">=", ">": "<", ">=": "<=", "=": "=", "<>": "<>"}


def _pass_kind(expr: Any) -> int:
    """Which passes *expr* tests: 1 for ``viz.pass``, 2 for ``feature.pass``."""
    if isinstance(expr, dict):
        sysid = expr.get("sysId")
        kind = _PASS_IDS.get(sysid, 0) if isinstance(sysid, str) else 0
        for value in expr.values():
            kind |= _pass_kind(value)
        return kind
    if isinstance(expr, list):
        kind = 0
        for value in expr:
            kind |= _pass_kind(value)
        return kind
    return 0


def _foreign_sysid(expr: Any) -> bool:
    """Whether *expr* reads a system identifier that is not a pass."""
    if isinstance(expr, dict):
        sysid = expr.get("sysId")
        if sysid is not None:
            return sysid not in _PASS_IDS and sysid != _SCALE
        return any(_foreign_sysid(v) for v in expr.values())
    if isinstance(expr, list):
        return any(_foreign_sysid(v) for v in expr)
    return False


class _Unresolvable(Exception):
    """A pass cannot be known without the values of the properties it uses."""


def _pass_numbers(
    expr: Any,
    found: dict[str, set[Any]],
    domains: Mapping[str, Sequence[Any]] | None = None,
) -> None:
    """Collect the numbers that ``viz.pass`` and ``feature.pass`` are compared to."""
    if isinstance(expr, dict):
        depends = _pass_expression(expr)
        if depends is not None:
            sysid, formula = depends
            found[sysid] |= {value for _, value in _evaluations(formula, domains)}
            return
        args = expr.get("args")
        if (
            expr.get("op") == "="
            and isinstance(args, list)
            and len(args) == 2
            and isinstance(args[0], dict)
            and args[0].get("sysId") in _PASS_IDS
            and isinstance(args[1], (int, float))
            and not isinstance(args[1], bool)
        ):
            found[args[0]["sysId"]].add(args[1])
        for value in expr.values():
            _pass_numbers(value, found, domains)
    elif isinstance(expr, list):
        for value in expr:
            _pass_numbers(value, found, domains)


def _pass_expression(expr: Any) -> tuple[str, Any] | None:
    """``(sysId, formula)`` of a pass compared with a formula, ``pass = 2 * n``."""
    args = expr.get("args") if isinstance(expr, dict) else None
    if not (
        isinstance(expr, dict)
        and expr.get("op") == "="
        and isinstance(args, list)
        and len(args) == 2
    ):
        return None
    for left, right in ((args[0], args[1]), (args[1], args[0])):
        if (
            isinstance(left, dict)
            and left.get("sysId") in _PASS_IDS
            and isinstance(right, dict)
            and "sysId" not in right
        ):
            return left["sysId"], right
    return None


_ARITHMETIC = {
    "+": lambda a, b: a + b,
    "-": lambda a, b: a - b,
    "*": lambda a, b: a * b,
    "/": lambda a, b: a / b,
    "%": lambda a, b: a % b,
    "div": lambda a, b: a // b,
}


def _formula_properties(formula: Any) -> list[str]:
    if isinstance(formula, dict):
        if "property" in formula:
            return [str(formula["property"])]
        return [
            name for value in formula.values() for name in _formula_properties(value)
        ]
    if isinstance(formula, list):
        return [name for value in formula for name in _formula_properties(value)]
    return []


def _formula_value(formula: Any, values: Mapping[str, Any]) -> Any:
    if isinstance(formula, (int, float)) and not isinstance(formula, bool):
        return formula
    if isinstance(formula, dict):
        if "property" in formula:
            return values[str(formula["property"])]
        op = formula.get("op")
        args = formula.get("args")
        if op in _ARITHMETIC and isinstance(args, list) and len(args) == 2:
            return _ARITHMETIC[op](
                _formula_value(args[0], values), _formula_value(args[1], values)
            )
        if op == "-" and isinstance(args, list) and len(args) == 1:
            return -_formula_value(args[0], values)
    raise _Unresolvable


def _evaluations(
    formula: Any, domains: Mapping[str, Sequence[Any]] | None
) -> list[tuple[dict[str, Any], Any]]:
    """Each assignment of the properties of *formula*, with the value it gives."""
    names = list(dict.fromkeys(_formula_properties(formula)))
    known = domains or {}
    if any(name not in known for name in names):
        raise _Unresolvable
    if math.prod(len(known[name]) for name in names) > _MAX_EVALUATIONS:
        raise _Unresolvable
    out: list[tuple[dict[str, Any], Any]] = []
    for combination in itertools.product(*(known[n] for n in names)):
        values = dict(zip(names, combination, strict=True))
        try:
            out.append((values, _formula_value(formula, values)))
        except ZeroDivisionError:
            continue
    return out


def has_pass_formula(rule_dicts: list[dict[str, Any]]) -> bool:
    """Whether a selector, at any depth, compares a pass with a formula."""

    def visit(expr: Any) -> bool:
        if isinstance(expr, dict):
            depends = _pass_expression(expr)
            if depends is not None and _formula_properties(depends[1]):
                return True
            return any(visit(value) for value in expr.values())
        return isinstance(expr, list) and any(visit(value) for value in expr)

    return any(
        visit(rule.get("selector")) or has_pass_formula(rule.get("nestedRules") or [])
        for rule in rule_dicts
    )


_COMPARE = {
    "=": lambda a, b: a == b,
    "<>": lambda a, b: a != b,
    "<": lambda a, b: a < b,
    "<=": lambda a, b: a <= b,
    ">": lambda a, b: a > b,
    ">=": lambda a, b: a >= b,
}


def _static_comparison(expr: Any) -> tuple[str, str, Any] | None:
    """``(sysId, op, number)`` of a pass or scale compared with a number."""
    args = expr.get("args") if isinstance(expr, dict) else None
    op = expr.get("op") if isinstance(expr, dict) else None
    if op not in _COMPARE or not isinstance(args, list) or len(args) != 2:
        return None
    for left, right, flip in ((args[0], args[1], False), (args[1], args[0], True)):
        if (
            isinstance(left, dict)
            and left.get("sysId") in (*_PASS_IDS, _SCALE)
            and isinstance(right, (int, float))
            and not isinstance(right, bool)
        ):
            return left["sysId"], _FLIP[op] if flip else op, right
    return None


def _scale_breaks(expr: Any, found: set[Any]) -> bool:
    """Collect the numbers ``viz.sd`` is compared to; ``False`` if not only that."""
    if isinstance(expr, dict):
        sides = _static_comparison(expr)
        if sides is not None:
            if sides[0] == _SCALE:
                if sides[1] in ("=", "<>"):
                    return False
                found.add(sides[2])
            return True
        if expr.get("sysId") == _SCALE:
            return False
        return all(_scale_breaks(v, found) for v in expr.values())
    if isinstance(expr, list):
        return all(_scale_breaks(v, found) for v in expr)
    return True


def _either(a: Any, b: Any) -> Any:
    if a is True or b is True:
        return True
    if a is False:
        return b
    if b is False:
        return a
    return {"op": "or", "args": [a, b]}


def _subst(
    expr: Any,
    numbers: dict[str, Any],
    domains: Mapping[str, Sequence[Any]] | None = None,
) -> Any:
    """*expr* with the passes set to *numbers*, simplified (``True``/``False``)."""
    if not isinstance(expr, dict):
        return expr
    op = expr.get("op")
    args = expr.get("args")
    if op == "and" and isinstance(args, list):
        out: Any = True
        for arg in args:
            out = _and(out, _subst(arg, numbers, domains))
        return out
    if op == "or" and isinstance(args, list):
        out = False
        for arg in args:
            out = _either(out, _subst(arg, numbers, domains))
        return out
    if op == "not" and isinstance(args, list) and len(args) == 1:
        inner = _subst(args[0], numbers, domains)
        if isinstance(inner, bool):
            return not inner
        return {"op": "not", "args": [inner]}
    depends = _pass_expression(expr)
    if depends is not None and domains is not None:
        sysid, formula = depends
        try:
            matching = [
                values
                for values, value in _evaluations(formula, domains)
                if value == numbers[sysid]
            ]
        except _Unresolvable:
            return expr
        out = False
        for values in matching:
            holds: Any = True
            for name, value in values.items():
                holds = _and(holds, {"op": "=", "args": [{"property": name}, value]})
            out = _either(out, holds)
        return out
    sides = _static_comparison(expr)
    if sides is not None:
        sysid, cmp_op, number = sides
        return _COMPARE[cmp_op](numbers[sysid], number)
    return expr


def _disjoint(a: Any, b: Any) -> bool:
    return a is not None and b is not None and _contradicts([a, b], [])


def _overlap_inside(rule: dict[str, Any]) -> bool:
    """Whether two nested rules of *rule*, at any depth, can select a feature."""
    _, nested = _fold_selectorless(rule, rule.get("symbolizer") or {})
    drawing = [c for c in nested if _changes_drawing(c)]
    if any(
        not _disjoint(a.get("selector"), b.get("selector"))
        for i, a in enumerate(drawing)
        for b in drawing[i + 1 :]
    ):
        return True
    return any(_overlap_inside(c) for c in nested)


def _resolve(
    blocks: list[tuple[int, dict[str, Any]]],
    domains: Mapping[str, Sequence[Any]] | None = None,
    by_property: bool = False,
) -> list[dict[str, Any]] | None:
    """Resolve the rules of one data layer, pass by pass, into disjoint drawings.

    The Symbolizer of a feature, in a pass, results from every rule that selects
    it, merged in document order, and a pass other than 0 draws only the
    features that a rule testing it selects. Every pass is known (0 and the
    numbers ``viz.pass`` and ``feature.pass`` are compared to), so a selector is
    evaluated for each: what is left is a walk over the rules for the properties
    of the feature, which gives the selectors of the layers to draw, each with
    the pass it belongs to. Returns ``None`` when the rules do not need it (no
    rule tests a pass, no nested rules overlap), or cannot have it: a selector
    that reads another system identifier, such as a scale, or compares a pass to
    something else than a number.
    """
    steps: list[tuple[tuple[int, ...], Any, dict[str, Any], int]] = []
    foreign = False

    def visit(rule: dict[str, Any], acc: Any, order: tuple[int, ...]) -> None:
        nonlocal foreign
        selector = rule.get("selector")
        foreign = foreign or _foreign_sysid(selector)
        acc = _and(acc, selector)
        if acc is False:
            return
        if acc is True:
            acc = None
        sym, nested = _fold_selectorless(rule, rule.get("symbolizer") or {})
        tests = _pass_kind(acc)
        if sym or tests:
            steps.append((order, acc, sym, tests))
        for k, child in enumerate(nested):
            visit(child, acc, (*order, k))

    layer: Any | None = None
    for position, rule in blocks:
        top = rule.get("selector")
        if isinstance(top, dict):
            layer = layer or _and(
                None,
                next(
                    (a for a in _atoms(top) if _data_layer_ids(a)),
                    None,
                ),
            )
            top = _without_layer(top)
        shell = {**rule, "selector": top}
        visit(shell, None, (position,))
    if foreign:
        return None
    needs = any(step[3] for step in steps) or any(
        _overlap_inside(rule) for _, rule in blocks
    )
    if not needs and len(blocks) > 1:
        tops = [
            _without_layer(r.get("selector"))
            for _, r in blocks
            if r.get("symbolizer") or r.get("nestedRules")
        ]
        needs = any(
            not _disjoint(a, b) for i, a in enumerate(tops) for b in tops[i + 1 :]
        )
    if not needs:
        return None

    numbers: dict[str, set[Any]] = {_VIZ: {0}, _FEAT: {0}}
    breaks: set[Any] = set()
    for _, selector, _, _ in steps:
        try:
            _pass_numbers(selector, numbers, domains)
        except _Unresolvable:
            return None  # a pass that depends on a property with no known values
        if not _scale_breaks(selector, breaks):
            return None  # a scale compared to something else than a bound
    # a style that compares feature.pass keeps the test, for a target to map it
    feature_passes = numbers[_FEAT] != {0} or any(
        _pass_kind(selector) & 2 for _, selector, _, _ in steps
    )
    # the rule itself, for the layer it names (a target leaves it out if empty)
    head: dict[str, Any] = _carry_name(blocks[0][1])
    if layer is not None:
        head["selector"] = layer
    out: list[dict[str, Any]] = [head]
    bounds = sorted(breaks)
    # the scale ranges between the numbers it is compared to, with a scale in each
    ranges: list[tuple[Any, Any, Any]] = []
    edges = [None, *bounds, None]
    for k in range(len(edges) - 1):
        low, high = edges[k], edges[k + 1]
        if low is None and high is None:
            at_scale: Any = 0
        elif low is None:
            at_scale = high - 1
        elif high is None:
            at_scale = low + 1
        else:
            at_scale = (low + high) / 2
        ranges.append((low, high, at_scale))
    for viz in sorted(numbers[_VIZ]):
        for feat in sorted(numbers[_FEAT]):
            drawn_by_range: list[tuple[Any, Any, list[dict[str, Any]]]] = []
            for low, high, at_scale in ranges:
                at = {_VIZ: viz, _FEAT: feat, _SCALE: at_scale}
                walk: list[tuple[Any, ...]] = []
                for order, selector, sym, tests in steps:
                    evaluated = (
                        _subst(selector, at, domains) if selector is not None else None
                    )
                    if (
                        _pass_kind(evaluated)
                        or _scale_breaks(evaluated, set()) is False
                    ):
                        return None  # a pass or scale compared to something else
                    if evaluated is False:
                        continue
                    walk.append(
                        (order, None if evaluated is True else evaluated, sym, tests)
                    )
                drawn = _drawings(walk, viz, feat, by_property)
                for drawing in drawn:
                    selector = _and(layer, drawing["selector"])
                    if viz != 0:
                        selector = _and(selector, _pass_test(_VIZ, viz))
                    if feature_passes:
                        selector = _and(selector, _pass_test(_FEAT, feat))
                    drawing["selector"] = selector
                # ranges that draw the same are one range
                if drawn_by_range and drawn_by_range[-1][2] == drawn:
                    previous = drawn_by_range[-1]
                    drawn_by_range[-1] = (previous[0], high, previous[2])
                else:
                    drawn_by_range.append((low, high, drawn))
            for low, high, drawn in drawn_by_range:
                for drawing in drawn:
                    selector = drawing["selector"]
                    if low is not None:
                        selector = _and(selector, _scale_test(">=", low))
                    if high is not None:
                        selector = _and(selector, _scale_test("<", high))
                    node: dict[str, Any] = {}
                    if selector is not None:
                        node["selector"] = selector
                    node["symbolizer"] = drawing["symbolizer"]
                    if "cases" in drawing:
                        node["cases"] = drawing["cases"]
                    out.append(node)
    return out


_PARTS = ("fill", "stroke", "marker", "label")


def _drawings(
    walk: list[tuple[Any, ...]], viz: Any, feat: Any, by_property: bool = False
) -> list[dict[str, Any]]:
    """What is drawn in a pass and a scale: selectors with their symbolizers.

    The rules are walked together. When they give many drawings, or more
    combinations than are drawn, each part of the symbolizer (fill, stroke,
    marker, label) is walked on its own: the rules that set different parts then
    add up their drawings instead of multiplying them.
    """

    def collect(states: list[_PassState]) -> list[dict[str, Any]]:
        return [
            {"selector": state.selector, "symbolizer": state.sym}
            for state in states
            if state.selector is not False
            and state.sym
            and (viz == 0 or state.tests & 1)
            and (feat == 0 or state.tests & 2)
        ]

    together: list[dict[str, Any]] | None = None
    try:
        together = collect(_walk(walk, [], {}, strict=True))
    except _TooManyStates:
        pass
    parts = {part for step in walk for part in _PARTS if part in step[2]}
    if together is not None and (len(together) <= _MAX_TOGETHER or len(parts) < 2):
        return together
    out: list[dict[str, Any]] = []
    for part in _PARTS:
        steps = []
        for order, selector, sym, tests in walk:
            own = {k: v for k, v in sym.items() if k == part or k not in _PARTS}
            if own or tests:
                steps.append((order, selector, own, tests))
        if not any(part in step[2] for step in steps):
            continue
        # a pass draws only what a rule testing it selects: not expressed by cases
        if by_property and viz == 0 and feat == 0:
            try:
                out.extend(collect(_walk(steps, [], {}, strict=True)))
                continue
            except _TooManyStates:
                drawing = _cases(part, steps)
                if drawing is not None:
                    out.append(drawing)
                    continue
        out.extend(collect(_walk(steps, [], {})))
    return out


# the properties that can depend on the data, with the value when no rule sets one
_DATA_DRIVEN: dict[str, dict[str, Any]] = {
    "fill": {"color": "#000000", "opacity": 1},
    "stroke": {"color": "#000000", "width": {"px": 1}, "opacity": 1},
}


def pixels(value: Any) -> Any:
    """The number of a width in pixels, else ``None``."""
    if isinstance(value, dict):
        if set(value) == {"px"}:
            return value["px"]
        if set(value) == {"value", "unit"} and value["unit"] == "px":
            return value["value"]
    return None


def _is_literal(prop: str, value: Any) -> bool:
    """Whether *value* of *prop* is a constant that can be an output of a case."""
    if prop == "width":
        value = pixels(value)
    elif prop == "color":
        if isinstance(value, str):
            return True
        return isinstance(value, list) and all(isinstance(v, int) for v in value)
    return isinstance(value, (int, float)) and not isinstance(value, bool)


def _cases(part: str, steps: list[tuple[Any, ...]]) -> dict[str, Any] | None:
    """One drawing of *part*, each property chosen by the rules that set it.

    ``None`` when a rule sets something that cannot depend on the data.
    """
    defaults = _DATA_DRIVEN.get(part)
    if defaults is None:
        return None
    base: dict[str, Any] = {}
    cases: dict[str, list[tuple[Any, Any]]] = {}
    selectors: list[Any] = []
    always = False
    for _, selector, sym, _ in steps:
        if not sym:
            continue
        values = sym.get(part)
        if set(sym) != {part} or not isinstance(values, dict):
            return None
        if not all(k in defaults and _is_literal(k, v) for k, v in values.items()):
            return None
        for prop, value in values.items():
            if selector is None:
                base[prop] = value
                cases[prop] = []
            else:
                # the rule set last wins, so it is tried first
                cases.setdefault(prop, []).insert(0, (selector, value))
        if selector is None:
            always = True
        else:
            selectors.append(selector)
    drawn: Any = None
    if not always:
        for selector in selectors:
            drawn = selector if drawn is None else _or(drawn, selector)
    return {
        "selector": drawn,
        "symbolizer": {part: {p: base.get(p, defaults[p]) for p in cases}},
        "cases": {part: cases},
    }


def _scale_test(op: str, number: Any) -> dict[str, Any]:
    return {"op": op, "args": [{"sysId": _SCALE}, number]}


_VIZ = "viz.pass"
_FEAT = "feature.pass"


def _pass_test(sysid: str, number: Any) -> dict[str, Any]:
    return {"op": "=", "args": [{"sysId": sysid}, number]}


def absorb_root_rules(
    rule_dicts: list[dict[str, Any]], keep: bool = False
) -> list[dict[str, Any]]:
    """Merge the selector-less rules at the root of a style sheet into the others.

    A rule without a selector applies to every feature, in document order: its
    properties are the starting point of the rules that follow it, which
    override them, and override those of the rules that precede it, nested rules
    included. Unless *keep* is set, it is then not a rule of its own (a target
    that has no rule without a layer, such as MapLibre, needs that). A ``null``
    is a value that unsets what an earlier rule set; the usual opening rule,
    ``{ fill: null; stroke: null; }``, before every rule with a selector, sets
    nothing and stays, as do the rules when none has a selector. Returns
    *rule_dicts* itself when there is nothing to merge.
    """
    first = next(
        (i for i, r in enumerate(rule_dicts) if r.get("selector") is not None),
        len(rule_dicts),
    )
    bases: list[dict[str, Any] | None] = []
    for position, rule in enumerate(rule_dicts):
        sym = rule.get("symbolizer") or {}
        # a ``null`` is a value: it unsets what an earlier rule set, so only an
        # opening rule made of ``null`` alone is a no-op
        sets = any(v is not None for v in sym.values()) or (
            bool(sym) and position > first
        )
        is_base = (
            rule.get("selector") is None
            and "name" not in rule
            and not rule.get("nestedRules")
            and sets
        )
        bases.append(dict(sym) if is_base else None)
    if not any(bases) or not any(
        r.get("selector") is not None for r, b in zip(rule_dicts, bases) if b is None
    ):
        return rule_dicts
    out: list[dict[str, Any]] = []
    for position, rule in enumerate(rule_dicts):
        if bases[position] is not None:
            if keep:
                out.append(rule)
            continue
        if rule.get("selector") is None:
            out.append(rule)
            continue
        before: dict[str, Any] = {}
        after: dict[str, Any] = {}
        for k, base in enumerate(bases):
            if base is not None:
                if k < position:
                    before = _deep_merge(before, base)
                else:
                    after = _deep_merge(after, base)
        merged = {
            **rule,
            "symbolizer": _deep_merge(before, rule.get("symbolizer") or {}),
        }
        out.append(_override(merged, after) if after else merged)
    return out


def _override(rule: dict[str, Any], sym: dict[str, Any]) -> dict[str, Any]:
    """*rule* with *sym* merged over its symbolizer and its nested rules'."""
    out = {**rule, "symbolizer": _deep_merge(rule.get("symbolizer") or {}, sym)}
    if rule.get("nestedRules"):
        out["nestedRules"] = [
            _override(c, sym) if c.get("symbolizer") else c for c in rule["nestedRules"]
        ]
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
    path: tuple[int, ...],
    root: list[dict[str, Any]],
    chain: tuple[tuple[tuple[int, ...], dict[str, Any]], ...],
) -> list[dict[str, Any]]:
    """Flatten *rule* and its refinements.

    *path* is the position of the rule in *root*, the rules of the style sheet,
    and *chain* its ancestors with theirs: a rule testing a pass has to be
    combined with the other rules of the style sheet (see :func:`_pass_variants`).
    """
    own_sym = rule.get("symbolizer") or {}
    merged_sym, refinements = _fold_selectorless(rule, _deep_merge(parent_sym, own_sym))
    merged_sel = _and(parent_selector, rule.get("selector"))
    if merged_sel is False:
        return []  # a rule that selects nothing, with its nested rules
    if merged_sel is True:
        merged_sel = None

    variants, absorbed = _pass_variants(
        rule, refinements, merged_sel, merged_sym, path, root, chain
    )
    # the position of a refinement is its position among all of them
    positions = {id(c): k for k, c in enumerate(refinements)}
    refinements = [
        c for c in refinements if id(c) not in absorbed and _changes_drawing(c)
    ]
    overlapping = [] if _tests_pass(rule.get("selector")) else _overlapping(refinements)
    taken = {id(c) for c in overlapping}
    refinements = [c for c in refinements if id(c) not in taken]
    result: list[dict[str, Any]] = []
    for variant_sel, variant_sym in variants:
        if overlapping:
            drawings = _refinement_variants(overlapping, variant_sel, variant_sym, path)
        else:
            drawings = [(variant_sel, variant_sym)]
        for k, (draw_sel, draw_sym) in enumerate(drawings):
            # nothing to exclude from a rule that draws nothing itself
            excluded = (
                _exclusion([c.get("selector") for c in refinements])
                if draw_sym
                else None
            )
            own = _and(draw_sel, excluded) if excluded is not None else draw_sel

            node = _carry_name(rule) if k == 0 else {}
            if own is not None:
                node["selector"] = own
            if draw_sym:
                node["symbolizer"] = draw_sym
            result.append(node)
        for child in refinements:
            result.extend(
                _flatten(
                    child,
                    variant_sel,
                    variant_sym,
                    (*path, positions[id(child)]),
                    root,
                    (*chain, (path, rule)),
                )
            )
    return result


def _overlapping(refinements: list[dict[str, Any]]) -> list[dict[str, Any]]:
    """The refinements that can select the same feature, with their nested rules.

    Those are resolved together, so that the later one does not repaint what
    the earlier one changed. Refinements that cannot overlap, and those that
    test a system identifier, are drawn one by one.
    """
    plain = [
        c for c in refinements if isinstance(c.get("selector"), dict) and _plain(c)
    ]
    if any(
        not _contradicts([a["selector"], b["selector"]], [])
        for i, a in enumerate(plain)
        for b in plain[i + 1 :]
    ):
        return plain
    return []


def _refinement_variants(
    refinements: list[dict[str, Any]],
    selector: Any | None,
    sym: dict[str, Any],
    path: tuple[int, ...],
) -> list[tuple[Any | None, dict[str, Any]]]:
    """The (selector, symbolizer) pairs that overlapping refinements give."""
    seed = [selector] if selector is not None else []
    steps = sorted(_own_steps(refinements, path), key=lambda step: step[0])
    states = _walk(steps, seed, sym)
    return [
        (_and(selector, s.selector), s.sym) for s in states if s.selector is not False
    ]


def _changes_drawing(rule: dict[str, Any]) -> bool:
    """Whether *rule* sets a property, or selects features for a pass.

    A refinement that does nothing of the sort is not drawn: it would stack its
    parent's symbolizer over another refinement of the same feature.
    """
    sym, nested = _fold_selectorless(rule, rule.get("symbolizer") or {})
    return bool(
        sym
        or _tests_pass(rule.get("selector"))
        or any(_changes_drawing(c) for c in nested)
    )


def _tests_pass(expr: Any) -> bool:
    """Whether *expr* (a selector) refers to ``viz.pass`` or ``feature.pass``."""
    if isinstance(expr, dict):
        if expr.get("sysId") in ("viz.pass", "feature.pass"):
            return True
        return any(_tests_pass(v) for v in expr.values())
    if isinstance(expr, list):
        return any(_tests_pass(v) for v in expr)
    return False


_MAX_PASS_STATES = 512
# drawings above which the parts of the symbolizer are drawn on their own
_MAX_TOGETHER = 32


def _atoms(selector: Any) -> list[Any]:
    """The conjuncts of *selector*."""
    if isinstance(selector, dict) and selector.get("op") == "and":
        return [atom for arg in selector.get("args", []) for atom in _atoms(arg)]
    return [selector]


def _equality(atom: Any) -> tuple[str, Any] | None:
    """``(property, literal)`` of a ``property = literal`` atom."""
    args = atom.get("args") if isinstance(atom, dict) else None
    if (
        isinstance(atom, dict)
        and atom.get("op") == "="
        and isinstance(args, list)
        and len(args) == 2
        and isinstance(args[0], dict)
        and "property" in args[0]
        and not isinstance(args[1], (dict, list))
    ):
        return str(args[0]["property"]), args[1]
    return None


def _contradicts(applied: list[Any], refused: list[Any]) -> bool:
    """Whether no feature can match every *applied* and none of the *refused*."""
    holds = [atom for sel in applied for atom in _atoms(sel)]
    seen: dict[str, Any] = {}
    for atom in holds:
        eq = _equality(atom)
        if eq is not None:
            if seen.setdefault(eq[0], eq[1]) != eq[1]:
                return True
    return any(all(atom in holds for atom in _atoms(sel)) for sel in refused)


def _companions(
    root: list[dict[str, Any]],
    ancestors: set[int],
    own: int,
    merged_sel: Any | None,
) -> list[tuple[tuple[int, ...], Any, dict[str, Any]]]:
    """The rules of the style sheet that a pass rule is combined with.

    Each is ``(order, selector, symbolizer)``: the selector is the rule's own
    one, joined with its parents', and the symbolizer is the rule's own only,
    because its parent is a companion of its own. The order is the document
    order. The rule itself (*own*, an ``id``) and its descendants are not
    companions, nor are its *ancestors*, but their other nested rules are.
    Rules without a symbolizer, or limited to another data layer, add nothing
    and are left out.
    """
    found: list[tuple[tuple[int, ...], Any, dict[str, Any]]] = []

    def visit(rule: dict[str, Any], selector: Any, order: tuple[int, ...]) -> None:
        if id(rule) == own:
            return
        sym, nested = _fold_selectorless(rule, rule.get("symbolizer") or {})
        if id(rule) in ancestors:
            selector = None  # held by every state, as the rule's own selector
        elif sym:
            found.append((order, selector, sym))
        for k, child in enumerate(nested):
            child_sel = child.get("selector")
            if isinstance(child_sel, dict) and not _other_sysid(child_sel):
                visit(child, _and(selector, child_sel), (*order, k))

    for position, top in enumerate(root):
        selector = top.get("selector")
        if id(top) in ancestors or (
            isinstance(selector, dict) and not _other_sysid(selector)
        ):
            if _may_overlap(merged_sel, selector):
                visit(top, _without_layer(selector), (position,))
    return found


def _without_layer(selector: Any) -> Any | None:
    """*selector* without its ``dataLayer.id`` conjuncts, which a pass rule holds."""
    rest: Any | None = None
    for atom in _atoms(selector):
        if not _data_layer_ids(atom):
            rest = _and(rest, atom)
    return rest


def _other_sysid(expr: Any) -> bool:
    """Whether *expr* reads a system identifier other than the data layer."""
    if isinstance(expr, dict):
        sysid = expr.get("sysId")
        if sysid is not None:
            return bool(sysid != "dataLayer.id")
        return any(_other_sysid(v) for v in expr.values())
    if isinstance(expr, list):
        return any(_other_sysid(v) for v in expr)
    return False


def _plain(rule: dict[str, Any]) -> bool:
    """Whether no selector of *rule*, nested rules included, reads a system id."""
    return not _uses_sysid(rule.get("selector")) and all(
        _plain(c) for c in rule.get("nestedRules") or []
    )


def _own_steps(
    refinements: list[dict[str, Any]], order: tuple[int, ...]
) -> list[tuple[tuple[int, ...], Any, dict[str, Any]]]:
    """The refinements of a pass rule, as steps of its own walk (document order)."""
    found: list[tuple[tuple[int, ...], Any, dict[str, Any]]] = []

    def visit(rule: dict[str, Any], selector: Any, at: tuple[int, ...]) -> None:
        sym, nested = _fold_selectorless(rule, rule.get("symbolizer") or {})
        if sym:
            found.append((at, selector, sym))
        for k, child in enumerate(nested):
            visit(child, _and(selector, child.get("selector")), (*at, k))

    for k, child in enumerate(refinements):
        if isinstance(child.get("selector"), dict) and _plain(child):
            visit(child, child["selector"], (*order, k))
    return found


def _pass_variants(
    rule: dict[str, Any],
    refinements: list[dict[str, Any]],
    merged_sel: Any | None,
    merged_sym: dict[str, Any],
    path: tuple[int, ...],
    root: list[dict[str, Any]],
    chain: tuple[tuple[tuple[int, ...], dict[str, Any]], ...],
) -> tuple[list[tuple[Any | None, dict[str, Any]]], set[int]]:
    """The (selector, symbolizer) pairs a rule is drawn with.

    In a pass, the Symbolizer of a feature results from every rule that selects
    it, not only from the parents of the rule that tests the pass. A rule that
    tests ``viz.pass`` or ``feature.pass`` is therefore drawn once for each
    combination of the other rules of the style sheet (their nested rules
    included) that select the same feature, with the symbolizers merged in
    document order, and once where none of them does. Its own refinements are
    part of that walk, so that they merge in document order too; the ``id`` of
    those that are is returned with the pairs, they are not drawn again.
    """
    base: tuple[list[tuple[Any | None, dict[str, Any]]], set[int]] = (
        [(merged_sel, merged_sym)],
        set(),
    )
    if not _tests_pass(rule.get("selector")):
        return base
    ancestors = {id(a) for _, a in chain}
    companions = _companions(root, ancestors, id(rule), merged_sel)
    own_steps = _own_steps(refinements, path)
    if not companions and not own_steps:
        return base
    absorbed = {
        id(c) for c in refinements if isinstance(c.get("selector"), dict) and _plain(c)
    }
    companions = [*companions, *own_steps]
    own, _ = _fold_selectorless(rule, rule.get("symbolizer") or {})
    # Walk the rules in document order; a state is the rules that apply (their
    # selectors) and those that do not, with the symbolizer it results in. The
    # rule and its ancestors always apply.
    always = [
        (apath, None, _fold_selectorless(a, a.get("symbolizer") or {})[0])
        for apath, a in chain
    ]
    steps = sorted(
        [*companions, *always, (path, None, own)],
        key=lambda step: step[0],
    )
    seed = [merged_sel] if merged_sel is not None else []
    states = _walk(steps, seed, {})
    # the selector of the rule is kept out of the disjunctions
    variants = [
        (_and(merged_sel, s.selector), s.sym) for s in states if s.selector is not False
    ]
    return variants, absorbed


class _TooManyStates(Exception):
    """The rules give more combinations than are drawn."""


def _walk(
    steps: list[tuple[Any, ...]],
    seed: list[Any],
    start: dict[str, Any],
    strict: bool = False,
) -> list[_PassState]:
    """The combinations of rules that apply, and the symbolizer each gives.

    *steps* are ``(order, selector, symbolizer)`` in document order, a step
    without selector always applies. *seed* are the selectors known to hold.
    """
    parents = {c[0][:-1] for c in steps if len(c[0]) > 1}
    states = [_PassState(None, seed, [], frozenset(), start)]
    for step in steps:
        order, selector, sym = step[0], step[1], step[2]
        tests = step[3] if len(step) > 3 else 0
        if selector is None:  # a rule that always applies
            states = [s.merged(sym, tests) for s in states]
            continue
        applied_to: list[_PassState] = []
        refused: list[_PassState] = []
        for state in states:
            if len(order) > 1 and order[:-1] in state.off:
                refused.append(state.skipped(order))  # its parent does not apply
                continue
            if not _contradicts([*state.applied, selector], state.refused):
                applied_to.append(state.applying(selector).merged(sym, tests))
            if not _contradicts(state.applied, [*state.refused, selector]):
                refused.append(state.refusing(selector, order, order in parents))
        states = _group([*applied_to, *refused], selector, len(applied_to))
        if len(states) > _MAX_PASS_STATES:
            if strict:
                raise _TooManyStates
            logger.warning(
                "Rules that overlap give too many combinations: only the first "
                "%d are drawn.",
                _MAX_PASS_STATES,
            )
            states = states[:_MAX_PASS_STATES]
    return states


class _PassState:
    """A combination of sibling rules that apply, with the symbolizer it gives.

    *tests* tells which passes the rules that apply test: 1 for ``viz.pass``, 2
    for ``feature.pass``.
    """

    __slots__ = ("applied", "off", "refused", "selector", "sym", "tests")

    def __init__(
        self,
        selector: Any | None,
        applied: list[Any],
        refused: list[Any],
        off: frozenset[tuple[int, ...]],
        sym: dict[str, Any],
        tests: int = 0,
    ) -> None:
        self.selector = selector
        self.applied = applied
        self.refused = refused
        self.off = off
        self.sym = sym
        self.tests = tests

    def merged(self, sym: dict[str, Any], tests: int = 0) -> _PassState:
        return _PassState(
            self.selector,
            self.applied,
            self.refused,
            self.off,
            _deep_merge(self.sym, sym),
            self.tests | tests,
        )

    def applying(self, selector: Any) -> _PassState:
        # the selector of a nested rule holds its parent's: test it once
        held = [atom for sel in self.applied for atom in _atoms(sel)]
        new = (
            self.selector
            if all(atom in held for atom in _atoms(selector))
            else _and(self.selector, selector)
        )
        return _PassState(
            new,
            [*self.applied, selector],
            self.refused,
            self.off,
            self.sym,
            self.tests,
        )

    def refusing(
        self, selector: Any, order: tuple[int, ...], track: bool
    ) -> _PassState:
        rest = _exclusion([selector])
        return _PassState(
            _and(self.selector, rest) if rest is not None else self.selector,
            self.applied,
            [*self.refused, selector],
            self.off | {order} if track else self.off,
            self.sym,
            self.tests,
        )

    def skipped(self, order: tuple[int, ...]) -> _PassState:
        return _PassState(
            self.selector,
            self.applied,
            self.refused,
            self.off | {order},
            self.sym,
            self.tests,
        )

    def same_drawing(self, other: _PassState) -> bool:
        return (
            self.sym == other.sym
            and self.off == other.off
            and self.tests == other.tests
        )


def _group(states: list[_PassState], selector: Any, n_applied: int) -> list[_PassState]:
    """Join the states that give the same drawing into one, by a disjunction.

    When the rule that was just applied gives every state the same symbolizer,
    the states where it applies are exactly the features it selects.
    """
    applied, others = states[:n_applied], states[n_applied:]
    if applied and all(applied[0].same_drawing(s) for s in applied):
        # the applied states partition the features that the rule selects
        first = applied[0]
        applied = [
            _PassState(selector, [selector], [], first.off, first.sym, first.tests)
        ]
    out: list[_PassState] = []
    for state in [*applied, *others]:
        for k, other in enumerate(out):
            if other.same_drawing(state):
                out[k] = _PassState(
                    _or(other.selector, state.selector),
                    [],
                    [],
                    other.off,
                    other.sym,
                    other.tests,
                )
                break
        else:
            out.append(state)
    return out


def _all(atoms: list[Any]) -> Any | None:
    selector: Any = None
    for atom in atoms:
        selector = _and(selector, atom)
    return selector


def _or(a: Any | None, b: Any | None) -> Any | None:
    """*a* or *b*, without the conditions that make no difference.

    What the two have in common is taken out, and nothing is left of the rest
    when one side holds no other condition (``x or (x and y)``) or the two are
    opposite (``y or not y``). The states of a walk are joined this way: a rule
    that does not change a drawing would otherwise stay in its selector, which
    doubles in length with each such rule.
    """
    if a is None or b is None:
        return None
    first, second = _atoms(a), _atoms(b)
    common = [atom for atom in first if atom in second]
    rest_a = [atom for atom in first if atom not in common]
    rest_b = [atom for atom in second if atom not in common]
    shared = _all(common)
    if not rest_a or not rest_b:
        return shared
    if len(rest_a) == len(rest_b) == 1 and (
        rest_a[0] == {"op": "not", "args": [rest_b[0]]}
        or rest_b[0] == {"op": "not", "args": [rest_a[0]]}
    ):
        return shared
    return _and(shared, {"op": "or", "args": [_all(rest_a), _all(rest_b)]})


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
