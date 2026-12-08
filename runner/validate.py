#!/usr/bin/env python3
"""Validate a ledger entry YAML against schema v0 mandatory fields.

Usage: python3 validate.py <entry.yaml> [...]
Exit 0 = all valid, 1 = violations found.
Uses PyYAML if available; otherwise falls back to a minimal stdlib
key-presence scan (checks mandatory keys appear at expected nesting
by indentation, and hash fields are non-empty sha256: values).
"""
import re
import sys

MANDATORY = [
    "id", "version", "status", "title", "domain",
    "statement.informal", "statement.informal_confirmed_by",
    "statement.formal_restatement", "statement.formal_statement_hash",
    "provenance.generator", "provenance.generator_version",
    "provenance.generated_at", "provenance.prompt_policy_hash",
    "certificate.type", "certificate.path", "certificate.sha256",
    "certificate.toolchain", "certificate.env_lock_hash",
    "independent_reconstruction.comparison",
    "audit.kernel_check", "audit.grade", "audit.evidence",
    "audit.reproducibility.command",
    "human_judgement", "anchors.committed_by", "errata",
]
HASH_FIELDS = [
    "statement.formal_statement_hash", "provenance.prompt_policy_hash",
    "certificate.sha256", "certificate.env_lock_hash",
]
GRADES = {"A", "B", "C", "F", "N"}


def get_path(obj, path):
    cur = obj
    for part in path.split("."):
        if not isinstance(cur, dict) or part not in cur:
            return None
        cur = cur[part]
    return cur


def validate_with_yaml(text):
    import yaml
    data = yaml.safe_load(text)
    errors = []
    if not isinstance(data, dict):
        return ["top level is not a mapping"]
    for field in MANDATORY:
        v = get_path(data, field)
        if v is None or v == "":
            errors.append(f"missing/empty mandatory field: {field}")
    for field in HASH_FIELDS:
        v = get_path(data, field)
        if v is not None and not re.fullmatch(r"sha256:[0-9a-fA-F]{16,}", str(v)):
            errors.append(f"hash field malformed: {field} = {v!r}")
    grade = get_path(data, "audit.grade")
    if grade is not None and grade not in GRADES:
        errors.append(f"invalid grade: {grade!r}")
    if get_path(data, "audit.grade") == "A":
        if get_path(data, "independent_reconstruction.comparison") != "agree":
            errors.append("grade A requires independent_reconstruction.comparison == agree")
    return errors


def validate_stdlib(text):
    """Fallback: indentation-based key scan, no YAML parser."""
    errors = []
    present = set()
    stack = []  # (indent, key)
    for line in text.splitlines():
        if not line.strip() or line.strip().startswith("#"):
            continue
        m = re.match(r"^(\s*)([A-Za-z_][\w]*):\s*(.*)$", line)
        if not m:
            continue
        indent, key, val = len(m.group(1)), m.group(2), m.group(3)
        while stack and stack[-1][0] >= indent:
            stack.pop()
        path = ".".join([k for _, k in stack] + [key])
        present.add(path)
        if val and "sha256:" in val:
            hv = val.strip().strip('"\'')
            if not re.fullmatch(r"sha256:[0-9a-fA-F]{16,}", hv):
                errors.append(f"hash field malformed: {path} = {hv!r}")
        if key == "grade" and val.strip() not in GRADES:
            errors.append(f"invalid grade: {val.strip()!r}")
        stack.append((indent, key))
    for field in MANDATORY:
        if field not in present:
            errors.append(f"missing mandatory field: {field}")
    return errors


def main(argv):
    if len(argv) < 2:
        print(__doc__)
        return 2
    try:
        import yaml  # noqa: F401
        validator, mode = validate_with_yaml, "pyyaml"
    except ImportError:
        validator, mode = validate_stdlib, "stdlib-fallback"
    rc = 0
    for path in argv[1:]:
        with open(path, encoding="utf-8") as f:
            text = f.read()
        errors = validator(text)
        if errors:
            rc = 1
            print(f"FAIL {path} [{mode}]")
            for e in errors:
                print(f"  - {e}")
        else:
            print(f"OK   {path} [{mode}]")
    return rc


if __name__ == "__main__":
    sys.exit(main(sys.argv))
