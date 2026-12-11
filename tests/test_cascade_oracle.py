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

from pycartosym.codecs._cascade import _deep_merge, flatten_cascade_rules

_KIND = ("a", "b", "c")
_SIZE = (1, 2, 3)
_PASSES = (0, 1, 2)
_COLORS = ("red", "green", "blue")
_FEATURES = [
    ({"kind": kind, "size": size}, p)
    for kind, size, p in itertools.product(_KIND, _SIZE, _PASSES)
]


def _eq(sort: str, value: Any) -> dict[str, Any]:
    if sort == "pass":
        return {"op": "=", "args": [{"sysId": "viz.pass"}, value]}
    return {"op": "=", "args": [{"property": sort}, value]}


def _atom(rng: random.Random, allow_pass: bool) -> dict[str, Any]:
    kinds = ["kind", "kind", "size", "gt"] + (["pass"] if allow_pass else [])
    sort = rng.choice(kinds)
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


def _rule(
    rng: random.Random, depth: int, in_pass: bool = False, selectorless: bool = False
) -> dict:
    # a pass inside a rule that tests another pass is left out
    rule: dict[str, Any] = {}
    if not selectorless:
        rule["selector"] = _selector(rng, not in_pass)
    in_pass = in_pass or _tests_pass(rule.get("selector"))
    sym = _symbolizer(rng)
    if sym:
        rule["symbolizer"] = sym
    if depth < 2:
        children = [
            _rule(rng, depth + 1, in_pass, selectorless=rng.random() < 0.15)
            for _ in range(rng.choice((0, 0, 1, 2)))
        ]
        if children:
            rule["nestedRules"] = children
    return rule


def _generate(seed: int) -> list[dict[str, Any]]:
    rng = random.Random(seed)
    return [_rule(rng, 0) for _ in range(rng.randint(1, 4))]


def _holds(expr: Any, feature: dict[str, Any], pass_number: int) -> bool:
    """Evaluate a selector built from the shapes above."""
    if expr is None:
        return True
    op = expr["op"]
    if op == "and":
        return all(_holds(a, feature, pass_number) for a in expr["args"])
    if op == "or":
        return any(_holds(a, feature, pass_number) for a in expr["args"])
    if op == "not":
        return not _holds(expr["args"][0], feature, pass_number)
    left, right = expr["args"]
    value = pass_number if "sysId" in left else feature[left["property"]]
    return value == right if op == "=" else value > right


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


def _subtree_tests_pass(rule: dict[str, Any]) -> bool:
    return _tests_pass(rule.get("selector")) or any(
        _subtree_tests_pass(c) for c in rule.get("nestedRules") or []
    )


def _reference(
    rules: list[dict[str, Any]], feature: dict[str, Any], pass_number: int
) -> tuple[dict[str, Any], int, bool]:
    """The symbolizer a feature is drawn with in a pass, ``{}`` if not drawn.

    Also the number of selected rules that test the pass, and whether a rule
    has two refinements that select the feature, one of them with a rule that
    tests a pass below it.
    """
    sym: dict[str, Any] = {}
    drawn = False
    testing = 0
    overlap = False

    def visit(rule: dict[str, Any], inherited: bool) -> None:
        nonlocal sym, drawn, testing, overlap
        selector = rule.get("selector")
        if not _holds(selector, feature, pass_number):
            return
        own_test = _tests_pass(selector)
        tests = inherited or own_test
        testing += own_test
        drawn = drawn or tests or pass_number == 0
        rule_sym, refinements = _fold(rule)
        sym = _deep_merge(sym, rule_sym)
        chosen = [
            c for c in refinements if _holds(c.get("selector"), feature, pass_number)
        ]
        overlap = overlap or (
            len(chosen) > 1 and any(_subtree_tests_pass(c) for c in refinements)
        )
        for child in refinements:
            visit(child, tests)

    for rule in rules:
        visit(rule, False)
    return (sym if drawn else {}), testing, overlap


def _flattened(
    flat: list[dict[str, Any]], feature: dict[str, Any], pass_number: int
) -> dict[str, Any]:
    sym: dict[str, Any] = {}
    for rule in flat:
        selector = rule.get("selector")
        if not _holds(selector, feature, pass_number):
            continue
        if pass_number == 0 or _tests_pass(selector):
            sym = _deep_merge(sym, rule.get("symbolizer") or {})
    return sym


@pytest.mark.parametrize("seed", range(2000))
def test_flattened_cascade_draws_each_feature_as_the_rules_resolve_it(seed):
    rules = _generate(seed)
    flat = flatten_cascade_rules(rules)
    for feature, pass_number in _FEATURES:
        expected, testing, overlap = _reference(rules, feature, pass_number)
        if testing > 1:
            continue  # each rule that tests the pass is drawn as its own layer
        if overlap and pass_number == 0:
            continue  # a refinement with a pass rule below is drawn on its own
        assert _flattened(flat, feature, pass_number) == expected, (
            feature,
            pass_number,
        )
