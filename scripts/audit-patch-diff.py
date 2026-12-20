#!/usr/bin/env python3
"""Audit the real scope of the 500C upstream patches.

A text-substitution patch can remove far more than it intends to. This tool
reads the applied diff, lists every C definition and switch case label that the
patch removes or adds, flags references that survive the removal, and fails
when the patch removes something the policy does not explicitly allow.
"""
# SPDX-License-Identifier: Apache-2.0
import argparse
import json
import re
import sys
from pathlib import Path

DEF_RE = re.compile(
    r"^(?:static\s+|inline\s+|_Noreturn\s+)*"
    r"[A-Za-z_][A-Za-z0-9_]*(?:\s*\**\s*|\s+)"
    r"([A-Za-z_][A-Za-z0-9_]*)\s*\([^;{}]*\)\s*\{?\s*$"
)
CASE_RE = re.compile(r"^\s*case\s+([^:]+?):\s*(?:/\*.*?\*/|//.*)?$")
DIFF_FILE_RE = re.compile(r"^\+\+\+ b/(.+)$")


def parse_patch(patch_text):
    """Return {path: {removed_defs, removed_cases, added_defs, added_cases,
    removed_lines, added_lines}} for a unified diff."""
    result = {}
    current = None
    for line in patch_text.splitlines():
        if line.startswith("+++ b/"):
            match = DIFF_FILE_RE.match(line)
            current = match.group(1)
            result[current] = {
                "removed_defs": [],
                "removed_cases": [],
                "added_defs": [],
                "added_cases": [],
                "removed_lines": 0,
                "added_lines": 0,
            }
            continue
        if line.startswith(("+++ ", "--- ", "@@ ", "diff ", "index ")):
            continue
        if current is None:
            continue
        if line.startswith("-"):
            body = line[1:]
            result[current]["removed_lines"] += 1
            match = DEF_RE.match(body)
            if match:
                result[current]["removed_defs"].append(match.group(1))
            match = CASE_RE.match(body)
            if match:
                result[current]["removed_cases"].append(match.group(1))
        elif line.startswith("+"):
            body = line[1:]
            result[current]["added_lines"] += 1
            match = DEF_RE.match(body)
            if match:
                result[current]["added_defs"].append(match.group(1))
            match = CASE_RE.match(body)
            if match:
                result[current]["added_cases"].append(match.group(1))
    return result


def find_dangling_names(per_file, sources):
    """Names removed by the patch that are still referenced in the patched file."""
    dangling = {}
    for path, stats in per_file.items():
        text = sources.get(path)
        if text is None:
            continue
        hits = []
        for name in stats["removed_defs"]:
            # A definition is gone, but a call may survive.
            call_re = re.compile(r"\b" + re.escape(name) + r"\s*\(")
            if any(call_re.search(line) for line in text.splitlines()):
                hits.append(name)
        if hits:
            dangling[path] = hits
    return dangling


def audit(per_file, policy, dangling):
    """Compare the observed patch scope against the policy and list violations."""
    allowed = set(policy.get("allowed_removed_defs", []))
    allowed_cases = set(policy.get("allowed_removed_cases", []))
    max_removed = policy.get("max_removed_lines")
    violations = []
    for path, stats in sorted(per_file.items()):
        for name in stats["removed_defs"]:
            if name not in allowed:
                violations.append(f"{path}: definition '{name}' removed but not allowed by policy")
        for name in stats["removed_cases"]:
            if name not in allowed_cases:
                violations.append(f"{path}: case '{name}' removed but not allowed by policy")
        if max_removed is not None and stats["removed_lines"] > max_removed:
            violations.append(
                f"{path}: {stats['removed_lines']} lines removed, policy allows {max_removed}"
            )
    for path, names in sorted(dangling.items()):
        for name in names:
            violations.append(f"{path}: '{name}' is removed but still referenced")
    return violations


def render_report(per_file, dangling, violations, policy_path):
    lines = ["# 500C patch scope audit", ""]
    lines.append(f"Policy: `{policy_path}`")
    lines.append("")
    for path, stats in sorted(per_file.items()):
        lines.append(f"## {path}")
        lines.append(
            f"- lines: +{stats['added_lines']} / -{stats['removed_lines']}"
        )
        for label, key in (
            ("definitions added", "added_defs"),
            ("definitions removed", "removed_defs"),
            ("cases added", "added_cases"),
            ("cases removed", "removed_cases"),
        ):
            values = stats[key]
            lines.append(f"- {label}: {len(values)}" + (f" -> {', '.join(values)}" if values else ""))
        lines.append("")
    lines.append("## Surviving references to removed definitions")
    if not dangling:
        lines.append("- none")
    for path, names in sorted(dangling.items()):
        lines.append(f"- {path}: {', '.join(names)}")
    lines.append("")
    lines.append("## Policy violations")
    if not violations:
        lines.append("- none")
    for violation in violations:
        lines.append(f"- {violation}")
    lines.append("")
    return "\n".join(lines)


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--patch", required=True, help="unified diff produced by the patch scripts")
    parser.add_argument("--policy", required=True, help="JSON policy describing the allowed patch scope")
    parser.add_argument("--source-root", default=None, help="tree holding the patched files, for dangling-reference checks")
    parser.add_argument("--report", default=None, help="optional markdown report path")
    parser.add_argument("--json", default=None, help="optional JSON summary path")
    args = parser.parse_args(argv)

    patch_text = Path(args.patch).read_text()
    per_file = parse_patch(patch_text)
    if not per_file:
        print("audit: patch is empty; the patch scripts changed nothing", file=sys.stderr)
        return 1
    policy = json.loads(Path(args.policy).read_text())

    sources = {}
    if args.source_root:
        root = Path(args.source_root)
        for path in per_file:
            candidate = root / path
            if candidate.is_file():
                sources[path] = candidate.read_text()

    dangling = find_dangling_names(per_file, sources)
    violations = audit(per_file, policy, dangling)

    report = render_report(per_file, dangling, violations, args.policy)
    if args.report:
        Path(args.report).write_text(report)
    if args.json:
        Path(args.json).write_text(json.dumps(
            {"per_file": per_file, "dangling": dangling, "violations": violations}, indent=2
        ))

    removed = sum(s["removed_lines"] for s in per_file.values())
    added = sum(s["added_lines"] for s in per_file.values())
    print(f"patch scope: {len(per_file)} files, +{added} / -{removed} lines")
    for path, stats in sorted(per_file.items()):
        print(f"  {path}: +{stats['added_lines']} / -{stats['removed_lines']}")
        if stats["removed_defs"]:
            print(f"    removed definitions: {', '.join(stats['removed_defs'])}")
        if stats["removed_cases"]:
            print(f"    removed cases: {', '.join(stats['removed_cases'])}")
        if stats["added_cases"]:
            print(f"    added cases: {', '.join(stats['added_cases'])}")
    if violations:
        print("policy violations:", file=sys.stderr)
        for violation in violations:
            print(f"  - {violation}", file=sys.stderr)
        return 1
    print("patch scope matches policy")
    return 0


if __name__ == "__main__":
    sys.exit(main())
