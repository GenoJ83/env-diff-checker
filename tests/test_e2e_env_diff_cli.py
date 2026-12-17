"""End-to-end tests for .env drift auditing, secret leak detection, SARIF output, and CLI exit gates."""
from __future__ import annotations

import json
import subprocess
import sys

from src.engine.diff_engine import EnvDiffEngine
from src.parsers.env_parser import EnvParser


def test_detects_missing_type_mismatch_empty_extra_and_template_leak():
    tmpl = EnvParser.parse_dotenv("PORT=8080\nAPI_KEY=live_non_placeholder_value\nURL=https://a.com\n")
    actual = EnvParser.parse_dotenv("PORT=not_an_int\nAPI_KEY=\nEXTRA=1\n")
    findings = EnvDiffEngine.audit(tmpl, actual)
    ids = {f.rule_id for f in findings}
    assert {"ENV001", "ENV002", "ENV003", "ENV004", "ENV005"}.issubset(ids)


def test_env_diff_cli_staging_fails_and_prod_passes():
    p_bad = subprocess.run(
        [sys.executable, "-m", "src.cli", "--template", "examples/.env.example", "--input", "examples/.env.staging", "--json"],
        capture_output=True, text=True,
    )
    assert p_bad.returncode == 1
    data = json.loads(p_bad.stdout)
    assert data["finding_count"] >= 4

    p_sarif = subprocess.run(
        [sys.executable, "-m", "src.cli", "--template", "examples/.env.example", "--input", "examples/.env.staging", "--format", "sarif", "--fail-level", "none"],
        capture_output=True, text=True, check=True,
    )
    assert json.loads(p_sarif.stdout)["version"] == "2.1.0"

    p_ok = subprocess.run(
        [sys.executable, "-m", "src.cli", "--template", "examples/.env.example", "--input", "examples/.env.prod", "--fail-level", "low"],
        capture_output=True, text=True, check=True,
    )
    assert "PASSED" in p_ok.stdout
