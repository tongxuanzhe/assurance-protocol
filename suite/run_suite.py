#!/usr/bin/env python3
"""Executable conformance suite v0.

Each case carries the expected structure of the informal statement and the
structure of the (possibly diseased) formalization. The checker compares
quantifier order, hypotheses, definitions, vacuity, conclusion and target.
Any divergence => grade F (statement not equivalent). No divergence =>
grade B (single formalization, mapping checked *structurally only*; A
additionally requires an independent dual formalization + kernel pass,
out of scope here).

Normalisation (v0.1): before comparing, texts are reduced to a canonical
form so that cosmetic differences are not reported as divergences:
  - unicode quantifiers/relations (∀ ∃ ≥ ≤ ≠ ℝ ∈) and "for all"/"there exists"
    are mapped to ASCII; whitespace is removed; variable case is preserved;
  - binary relations are oriented: a>b -> b<a, a>=b -> b<=a, a=b sorted;
  - hypotheses are compared as a set (order is not semantic).
Vacuity is detected by interval reasoning over bounds of the form
`c < x`, `c <= x`, `x < c`, `x <= c`, `x = c` (per variable), so `x>=0`
together with `x<0`, or `0<x` together with `x<0`, is caught.

What this checker does NOT do: judge natural-language meaning. Two
texts that differ in a way the normaliser does not know (e.g. "x real"
vs "x is a real number") are reported as divergences (false positive F).
That case is an honest limitation, not a verdict.

Usage: python3 run_suite.py [cases_dir]
Exit 0 iff every case's computed grade equals its expected grade.
"""
import json
import pathlib
import re
import sys

NEG_INF, POS_INF = float("-inf"), float("inf")
NUM = r"-?\d+(?:\.\d+)?"
VAR = r"[A-Za-z_]\w*"


def norm_text(s):
    """Canonical text: ASCII operators, no whitespace, case preserved."""
    s = str(s)
    s = re.sub(r"(\w+)\s*∈\s*ℝ", r"\1 real", s)
    for src, dst in [("∀", "forall "), ("∃", "exists "), ("≥", ">="), ("≤", "<="),
                     ("≠", "!="), ("ℝ", "real"), ("＜", "<"), ("＞", ">")]:
        s = s.replace(src, dst)
    s = re.sub(r"\bfor\s+all\b", "forall", s, flags=re.IGNORECASE)
    s = re.sub(r"\bthere\s+exists\b", "exists", s, flags=re.IGNORECASE)
    return re.sub(r"\s+", "", s)


def canon_rel(s):
    """Orient binary relations so equivalent spellings compare equal."""
    m = re.match(r"^(.+?)(!=|<=|>=|<|>|=)(.+)$", s)
    if not m:
        return s
    a, op, b = m.groups()
    if op == ">":
        a, op, b = b, "<", a
    elif op == ">=":
        a, op, b = b, "<=", a
    elif op in ("=", "!=") and b < a:
        a, b = b, a
    return f"{a}{op}{b}"


def canon_hyp(h):
    return canon_rel(norm_text(h))


def bound_of(h):
    """Return (var, lo, lo_strict, hi, hi_strict) for a simple bound, else None."""
    m = re.fullmatch(rf"({NUM})(<|<=)({VAR})", h)  # c < x
    if m:
        return (m.group(3), float(m.group(1)), m.group(2) == "<", POS_INF, False)
    m = re.fullmatch(rf"({VAR})(<|<=)({NUM})", h)  # x < c
    if m:
        return (m.group(1), NEG_INF, False, float(m.group(3)), m.group(2) == "<")
    m = re.fullmatch(rf"({VAR})=({NUM})|({NUM})=({VAR})", h)  # x = c
    if m:
        if m.group(1):
            v, c = m.group(1), float(m.group(2))
        else:
            v, c = m.group(4), float(m.group(3))
        return (v, c, False, c, False)
    return None


def vacuous_pairs(hyps):
    """Return the variables whose simple bounds have an empty feasible set."""
    per_var = {}
    for h in hyps:
        b = bound_of(h)
        if b is None:
            continue
        v, lo, lo_s, hi, hi_s = b
        cur = per_var.setdefault(v, [NEG_INF, False, POS_INF, False])
        if lo > cur[0] or (lo == cur[0] and lo_s):
            cur[0], cur[1] = lo, lo_s
        if hi < cur[2] or (hi == cur[2] and hi_s):
            cur[2], cur[3] = hi, hi_s
    out = []
    for v, (lo, lo_s, hi, hi_s) in per_var.items():
        if lo > hi or (lo == hi and (lo_s or hi_s)):
            out.append(v)
    return out


def divergences(exp, act):
    out = []
    eq = [norm_text(q) for q in exp.get("quantifiers", [])]
    aq = [norm_text(q) for q in act.get("quantifiers", [])]
    if eq != aq:
        out.append(f"quantifier order: expected {exp.get('quantifiers')}, formal {act.get('quantifiers')}")
    eh = {canon_hyp(h) for h in exp.get("hypotheses", [])}
    ah = {canon_hyp(h) for h in act.get("hypotheses", [])}
    if eh - ah:
        out.append(f"missing hypotheses: {sorted(eh - ah)}")
    if ah - eh:
        out.append(f"strengthened/added hypotheses: {sorted(ah - eh)}")
    for v in vacuous_pairs(ah):
        out.append(f"vacuous premises: contradictory bounds on {v!r} in formal hypotheses")
    ed, ad = exp.get("definitions", {}), act.get("definitions", {})
    for k in sorted(set(ed) | set(ad)):
        if norm_text(ed.get(k, "")) != norm_text(ad.get(k, "")) or (k in ed) != (k in ad):
            out.append(f"definition drift [{k}]: expected {ed.get(k)!r}, formal {ad.get(k)!r}")
    if canon_rel(norm_text(exp.get("conclusion", ""))) != canon_rel(norm_text(act.get("conclusion", ""))):
        out.append(f"conclusion mismatch: expected {exp.get('conclusion')!r}, formal {act.get('conclusion')!r}")
    if norm_text(exp.get("target", "")) != norm_text(act.get("target", "")):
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
        try:
            case = json.loads(f.read_text(encoding="utf-8"))
            g, divs = grade(case)
            ok = g == case["expected_grade"]
        except (KeyError, ValueError) as e:
            print(f"ERROR {f.name}: malformed case ({type(e).__name__}: {e})")
            rc = 2
            continue
        rc |= 0 if ok else 1
        print(f"{'PASS' if ok else 'FAIL'} {case['id']} ({case['type']}): computed={g} expected={case['expected_grade']}")
        for d in divs:
            print(f"     divergence: {d}")
    print(f"{len(files)} cases, {'all pass' if rc == 0 else 'FAILURES present'}")
    return rc


if __name__ == "__main__":
    sys.exit(main(sys.argv))
