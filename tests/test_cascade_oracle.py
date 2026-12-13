"""The flattened cascade draws each feature as the CartoSym rules resolve it.

A reference resolver applies the rules the way Part 1 defines them: the
Symbolizer of a feature, in a pass, is the merge, in document order, of every
rule that selects it, and a later pass draws only the features that a rule
testing the pass selects. It is compared with the flattened rules, evaluated
on the same features, for rule sets drawn at random (a fixed seed).
"""

import itertools
import random
from typing import Any

import pytest

from pycartosym.codecs import _cascade as cascade
from pycartosym.codecs._cascade import _deep_merge, flatten_cascade_rules

_KIND = ("a", "b", "c")
_LEVEL = (0, 1, 2)
_SIZE = (1, 2, 3)
_PASSES = (0, 1, 2, 3, 5)
_SCALES = (500, 2000, 8000)
_COLORS = ("red", "green", "blue")
_FEATURES = [
    ({"kind": kind, "size": size, "level": level}, (p, scale))
    for kind, size, level, p, scale in itertools.product(
        _KIND, _SIZE, _LEVEL, _PASSES, _SCALES
    )
]


def _eq(sort: str, value: Any) -> dict[str, Any]:
    if sort == "pass":
        return {"op": "=", "args": [{"sysId": "viz.pass"}, value]}
    return {"op": "=", "args": [{"property": sort}, value]}


def _atom(rng: random.Random, allow_pass: bool) -> dict[str, Any]:
    kinds = ["kind", "kind", "size", "gt", "scale"] + (["pass"] if allow_pass else [])
    sort = rng.choice(kinds)
    if sort == "scale":
        op = rng.choice(("<", ">=", "<=", ">"))
        return {"op": op, "args": [{"sysId": "viz.sd"}, rng.choice((1000, 5000))]}
    if sort == "pass" and rng.random() < 0.2:
        # the pass depends on a property: 1, 3 or 5
        formula = {
            "op": "+",
            "args": [{"op": "*", "args": [2, {"property": "level"}]}, 1],
        }
        return {"op": "=", "args": [{"sysId": "viz.pass"}, formula]}
    if sort == "pass":
        return _eq("pass", rng.choice((1, 2)))
    if sort == "kind":
        return _eq("kind", rng.choice(_KIND))
    if sort == "size":
        return _eq("size", rng.choice(_SIZE))
    return {"op": ">", "args": [{"property": "size"}, rng.choice((1, 2))]}


def _selector(rng: random.Random, allow_pass: bool) -> dict[str, Any]:
    atoms = [_atom(rng, allow_pass) for _ in range(rng.choice((1, 1, 2)))]
    if len(atoms) == 1:
        return atoms[0]
    return {"op": "and", "args": atoms}


def _symbolizer(rng: random.Random) -> dict[str, Any]:
    sym: dict[str, Any] = {}
    if rng.random() < 0.6:
        sym["stroke"] = {"color": rng.choice(_COLORS)}
    if rng.random() < 0.4:
        sym.setdefault("stroke", {})["width"] = {"px": float(rng.choice((1, 2, 3)))}
    if rng.random() < 0.3:
        sym["fill"] = {"color": rng.choice(_COLORS)}
    return sym


def _rule(rng: random.Random, depth: int, selectorless: bool = False) -> dict:
    rule: dict[str, Any] = {}
    if not selectorless:
        rule["selector"] = _selector(rng, True)
    sym = _symbolizer(rng)
    if sym:
        rule["symbolizer"] = sym
    if depth < 2:
        children = [
            _rule(rng, depth + 1, selectorless=rng.random() < 0.15)
            for _ in range(rng.choice((0, 0, 1, 2)))
        ]
        if children:
            rule["nestedRules"] = children
    return rule


def _generate(seed: int) -> list[dict[str, Any]]:
    rng = random.Random(seed)
    return [_rule(rng, 0) for _ in range(rng.randint(1, 4))]


_OPS = {
    "=": lambda a, b: a == b,
    ">": lambda a, b: a > b,
    "<": lambda a, b: a < b,
    ">=": lambda a, b: a >= b,
    "<=": lambda a, b: a <= b,
}


def _holds(expr: Any, feature: dict[str, Any], context: tuple[int, int]) -> bool:
    """Evaluate a selector built from the shapes above."""
    if expr is None:
        return True
    op = expr["op"]
    if op == "and":
        return all(_holds(a, feature, context) for a in expr["args"])
    if op == "or":
        return any(_holds(a, feature, context) for a in expr["args"])
    if op == "not":
        return not _holds(expr["args"][0], feature, context)
    left, right = expr["args"]
    if isinstance(right, dict):
        right = 2 * feature["level"] + 1  # the pass formula of the generator
    if "sysId" in left:
        value = context[0] if left["sysId"] == "viz.pass" else context[1]
    else:
        value = feature[left["property"]]
    return bool(_OPS[op](value, right))


def _tests_pass(expr: Any) -> bool:
    return "viz.pass" in repr(expr)


def _fold(rule: dict[str, Any]) -> tuple[dict[str, Any], list[dict[str, Any]]]:
    """The symbolizer of a rule with its selector-less nested rules merged in.

    A nested rule without a selector is the same as removing its curly
    brackets: its properties are the parent's, its own nested rules too.
    """
    sym = dict(rule.get("symbolizer") or {})
    refinements: list[dict[str, Any]] = []
    for child in rule.get("nestedRules") or []:
        if child.get("selector") is None:
            child_sym, child_refinements = _fold(child)
            sym = _deep_merge(sym, child_sym)
            refinements.extend(child_refinements)
        else:
            refinements.append(child)
    return sym, refinements


def _reference(
    rules: list[dict[str, Any]], feature: dict[str, Any], context: tuple[int, int]
) -> dict[str, Any]:
    """The symbolizer a feature is drawn with in a pass, ``{}`` if not drawn."""
    sym: dict[str, Any] = {}
    drawn = False

    def visit(rule: dict[str, Any], inherited: bool) -> None:
        nonlocal sym, drawn
        selector = rule.get("selector")
        if not _holds(selector, feature, context):
            return
        tests = inherited or _tests_pass(selector)
        drawn = drawn or tests or context[0] == 0
        rule_sym, refinements = _fold(rule)
        sym = _deep_merge(sym, rule_sym)
        for child in refinements:
            visit(child, tests)

    for rule in rules:
        visit(rule, False)
    return sym if drawn else {}


def _flattened(
    flat: list[dict[str, Any]], feature: dict[str, Any], context: tuple[int, int]
) -> dict[str, Any]:
    sym: dict[str, Any] = {}
    for rule in flat:
        selector = rule.get("selector")
        if not _holds(selector, feature, context):
            continue
        if context[0] == 0 or _tests_pass(selector):
            sym = _deep_merge(sym, rule.get("symbolizer") or {})
    return sym


@pytest.mark.parametrize("seed", range(1000))
def test_flattened_cascade_draws_each_feature_as_the_rules_resolve_it(seed):
    rules = _generate(seed)
    flat = flatten_cascade_rules(rules, domains={"level": _LEVEL})
    for feature, context in _FEATURES:
        expected = _reference(rules, feature, context)
        assert _flattened(flat, feature, context) == expected, (
            feature,
            context,
        )


@pytest.mark.parametrize("seed", range(1000))
def test_parts_drawn_on_their_own_draw_the_same(seed, monkeypatch):
    monkeypatch.setattr(cascade, "_MAX_TOGETHER", 0)
    rules = _generate(seed)
    flat = flatten_cascade_rules(rules, domains={"level": _LEVEL})
    for feature, context in _FEATURES:
        expected = _reference(rules, feature, context)
        assert _flattened(flat, feature, context) == expected, (feature, context)


def test_many_independent_rules_give_short_selectors():
    """A rule that does not change a drawing is not left in its selector."""
    rules = []
    for i in range(5):
        for prop, part, value in (
            ("a", "stroke", {"color": f"#0000{i}{i}"}),
            ("b", "stroke", {"width": {"px": i + 2}}),
            ("c", "fill", {"opacity": i / 10}),
        ):
            rules.append(
                {
                    "selector": {"op": "=", "args": [{"property": f"{prop}{i}"}, 1]},
                    "symbolizer": {part: value},
                }
            )
    flat = flatten_cascade_rules([{"nestedRules": rules}])
    assert len(flat) < 50
    assert len(str(flat)) < 100_000


def test_rules_that_set_different_parts_do_not_multiply_their_combinations(
    monkeypatch,
):
    monkeypatch.setattr(cascade, "_MAX_PASS_STATES", 10)
    rules = [
        {
            "selector": _eq("kind", "a"),
            "symbolizer": {"stroke": {"color": "red"}, "fill": {"color": "red"}},
        }
    ]
    for name, value in (("size", 1), ("size", 2), ("size", 3)):
        rules.append(
            {
                "selector": {"op": ">", "args": [{"property": name}, value]},
                "symbolizer": {"stroke": {"width": {"px": float(value)}}},
            }
        )
    for color in ("green", "blue", "red"):
        rules.append(
            {
                "selector": {
                    "op": "=",
                    "args": [{"property": "kind"}, color[0]],
                },
                "symbolizer": {"fill": {"color": color}},
            }
        )
    rules.append(
        {"selector": _eq("pass", 1), "symbolizer": {"stroke": {"color": "gray"}}}
    )
    flat = flatten_cascade_rules(rules, domains={"level": _LEVEL})
    for feature, context in _FEATURES:
        assert _flattened(flat, feature, context) == _reference(
            rules, feature, context
        ), (feature, context)
