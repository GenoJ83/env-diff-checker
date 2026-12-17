"""CLI entrypoint (`env-diff`) for auditing .env schema drift and template secret leaks."""
from __future__ import annotations

import argparse
import json
import sys

from src import __version__
from src.engine.diff_engine import SEVERITY_RANK, EnvDiffEngine
from src.parsers.env_parser import EnvParser


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="env-diff", description="Environment variable schema drift auditor & secret leak scanner")
    parser.add_argument("--version", action="version", version=f"%(prog)s {__version__}")
    parser.add_argument("--template", "-t", type=str, help="Path to template .env.example file")
    parser.add_argument("--input", "-i", type=str, help="Path to target .env file to audit")
    parser.add_argument("--format", choices=["table", "json", "sarif"], default="table")
    parser.add_argument("--json", action="store_true", help="Shorthand for --format json")
    parser.add_argument("--fail-level", choices=["low", "medium", "high", "critical", "none"], default="high")
    return parser


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    if not args.template or not args.input:
        print(f"[env-diff-checker] v{__version__} ready. Pass --template <.env.example> --input <.env> to audit.")
        return 0

    tmpl = EnvParser.parse_file(args.template)
    actual = EnvParser.parse_file(args.input)
    findings = EnvDiffEngine.audit(tmpl, actual)
    fmt = "json" if args.json else args.format

    if fmt == "json":
        print(json.dumps({"template": args.template, "target": args.input, "finding_count": len(findings), "findings": [f.to_dict() for f in findings]}, indent=2))
    elif fmt == "sarif":
        print(json.dumps(EnvDiffEngine.to_sarif(findings, args.input), indent=2))
    else:
        print(f"Env Drift Audit ({args.template} -> {args.input})")
        if not findings:
            print("  PASSED: 0 drift or secret-leak findings.")
        else:
            for f in findings:
                print(f"  [{f.severity:8s}] {f.rule_id} ({f.key}) {f.message}")

    if args.fail_level != "none":
        min_rank = SEVERITY_RANK[args.fail_level.upper()]
        if any(SEVERITY_RANK[f.severity] >= min_rank for f in findings):
            return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
