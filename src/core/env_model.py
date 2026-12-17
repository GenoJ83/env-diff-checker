"""Domain model for parsed .env entries and schema/security audit findings."""
from __future__ import annotations

from dataclasses import asdict, dataclass


@dataclass(frozen=True)
class EnvFinding:
    rule_id: str
    severity: str  # CRITICAL, HIGH, MEDIUM, LOW
    key: str
    message: str
    remediation: str

    def to_dict(self) -> dict[str, str]:
        return asdict(self)


class EnvEntry:
    def __init__(self, key: str, value: str, line_number: int = 0) -> None:
        self.key = key
        self.value = value
        self.line_number = line_number

    def inferred_type(self) -> str:
        v = self.value.strip().lower()
        if not v:
            return "empty"
        if v in ("true", "false", "1", "0"):
            return "boolean"
        if v.isdigit():
            return "integer"
        if v.startswith("http://") or v.startswith("https://"):
            return "url"
        return "string"
