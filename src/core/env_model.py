from typing import Dict, Any

class EnvEntry:
    def __init__(self, key: str, value: str):
        self.key = key
        self.value = value

    def inferred_type(self) -> str:
        v = self.value.strip().lower()
        if v in ("true", "false", "1", "0"): return "boolean"
        if v.isdigit(): return "integer"
        if v.startswith("http://") or v.startswith("https://"): return "url"
        return "string"
