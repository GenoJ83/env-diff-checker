"""Environment drift auditor, secret-leak scanner, and SARIF 2.1.0 exporter."""
from __future__ import annotations

import re
from typing import Any, Dict, List

from src.core.env_model import EnvEntry, EnvFinding

SEVERITY_RANK = {"LOW": 1, "MEDIUM": 2, "HIGH": 3, "CRITICAL": 4}
SENSITIVE_KEY_RE = re.compile(r"(SECRET|PASSWORD|TOKEN|API_KEY|PRIVATE_KEY|DSN)", re.IGNORECASE)
PLACEHOLDER_RE = re.compile(r"^(changeme|replace_me|your_|example|placeholder|xxx|<.+>|\$\{.+\})?$", re.IGNORECASE)


class EnvDiffEngine:
    @staticmethod
    def compare(template: Dict[str, EnvEntry], actual: Dict[str, EnvEntry]) -> Dict[str, Any]:
        missing = [k for k in template if k not in actual]
        extra = [k for k in actual if k not in template]
        type_mismatches = []
        for k in template:
            if k in actual:
                t_typ = template[k].inferred_type()
                a_typ = actual[k].inferred_type()
                if t_typ != "empty" and a_typ != "empty" and t_typ != a_typ:
                    type_mismatches.append(k)
        return {"missing_keys": missing, "extra_keys": extra, "type_mismatches": type_mismatches}

    @classmethod
    def audit(
        cls,
        template: Dict[str, EnvEntry],
        actual: Dict[str, EnvEntry],
        scan_template_leaks: bool = True,
    ) -> List[EnvFinding]:
        diff = cls.compare(template, actual)
        findings: List[EnvFinding] = []
        for k in diff["missing_keys"]:
            findings.append(EnvFinding("ENV001", "HIGH", k, f"Required key '{k}' is missing from target environment", f"Define {k} in the target .env file."))
        for k in diff["type_mismatches"]:
            findings.append(EnvFinding(
                "ENV002", "HIGH", k,
                f"Type drift for '{k}': expected {template[k].inferred_type()}, got {actual[k].inferred_type()}",
                f"Align value format of {k} with template schema.",
            ))
        for k, entry in actual.items():
            if k in template and not entry.value.strip():
                findings.append(EnvFinding("ENV003", "MEDIUM", k, f"Key '{k}' is present but empty in target environment", f"Provide a non-empty value for {k}."))
        for k in diff["extra_keys"]:
            findings.append(EnvFinding("ENV004", "LOW", k, f"Undocumented key '{k}' is absent from template", f"Document {k} in .env.example or remove dead config."))
        if scan_template_leaks:
            for k, entry in template.items():
                val = entry.value.strip()
                if SENSITIVE_KEY_RE.search(k) and val and not PLACEHOLDER_RE.match(val):
                    findings.append(EnvFinding(
                        "ENV005", "CRITICAL", k,
                        f"Potential real secret committed in template key '{k}'",
                        "Replace with an empty value or placeholder in .env.example and rotate the credential.",
                    ))
        return findings

    @staticmethod
    def to_sarif(findings: List[EnvFinding], target_file: str) -> dict[str, Any]:
        lvl = {"CRITICAL": "error", "HIGH": "error", "MEDIUM": "warning", "LOW": "note"}
        return {
            "$schema": "https://json.schemastore.org/sarif-2.1.0.json",
            "version": "2.1.0",
            "runs": [
                {
                    "tool": {"driver": {"name": "env-diff-checker", "version": "1.1.0"}},
                    "results": [
                        {
                            "ruleId": f.rule_id,
                            "level": lvl.get(f.severity, "warning"),
                            "message": {"text": f"[{f.key}] {f.message} ({f.remediation})"},
                            "locations": [{"physicalLocation": {"artifactLocation": {"uri": target_file}}}],
                        }
                        for f in findings
                    ],
                }
            ],
        }
