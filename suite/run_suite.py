#!/usr/bin/env python3
"""Executable conformance suite v0.

Each case carries the expected structure of the informal statement and the
structure of the (possibly diseased) formalization. The checker compares
quantifier order, hypotheses, definitions, vacuity, conclusion and target.
Any divergence => grade F (statement not equivalent). No divergence =>
grade B (single formalization, mapping checked; A additionally requires
independent dual formalization + kernel pass, out of scope here).

Usage: python3 run_suite.py [cases_dir]
Exit 0 iff every case's computed grade equals its expected grade.
"""
import json
import pathlib
import sys


def divergences(exp, act):
    out = []
    if exp.get("quantifiers") != act.get("quantifiers"):
        out.append(f"quantifier order: expected {exp.get('quantifiers')}, formal {act.get('quantifiers')}")
    eh, ah = set(exp.get("hypotheses", [])), set(act.get("hypotheses", []))
    if eh - ah:
        out.append(f"missing hypotheses: {sorted(eh - ah)}")
    if ah - eh:
        out.append(f"strengthened/added hypotheses: {sorted(ah - eh)}")
    # vacuity: contradictory bounds x > 0 and x < 0 on same variable
    hyps = act.get("hypotheses", [])
    for h1 in hyps:
        for h2 in hyps:
            if h1.replace(">", "<") == h2 and ">" in h1:
                out.append(f"vacuous premises: {h1!r} and {h2!r} are contradictory")
    ed, ad = exp.get("definitions", {}), act.get("definitions", {})
    for k in sorted(set(ed) | set(ad)):
        if ed.get(k) != ad.get(k):
            out.append(f"definition drift [{k}]: expected {ed.get(k)!r}, formal {ad.get(k)!r}")
    if exp.get("conclusion") != act.get("conclusion"):
        out.append(f"conclusion mismatch: expected {exp.get('conclusion')!r}, formal {act.get('conclusion')!r}")
    if exp.get("target") != act.get("target"):
        out.append(f"target mismatch: expected {exp.get('target')!r}, formal {act.get('target')!r}")
    return out


def grade(case):
    divs = divergences(case["expected_structure"], case["formal_structure"])
    return ("F" if divs else "B"), divs


def main(argv):
    cases_dir = pathlib.Path(argv[1]) if len(argv) > 1 else pathlib.Path(__file__).parent / "cases"
    files = sorted(cases_dir.glob("*.json"))
    if not files:
        print(f"no cases in {cases_dir}")
        return 2
    rc = 0
    for f in files:
        case = json.loads(f.read_text(encoding="utf-8"))
        g, divs = grade(case)
        ok = g == case["expected_grade"]
        rc |= 0 if ok else 1
        print(f"{'PASS' if ok else 'FAIL'} {case['id']} ({case['type']}): computed={g} expected={case['expected_grade']}")
        for d in divs:
            print(f"     divergence: {d}")
    print(f"{len(files)} cases, {'all pass' if rc == 0 else 'FAILURES present'}")
    return rc


if __name__ == "__main__":
    sys.exit(main(sys.argv))
