"""Standards-aware .env file parser handling quotes, export prefixes, and inline comments."""
from __future__ import annotations

import pathlib
from typing import Dict

from src.core.env_model import EnvEntry


def _strip_quotes(val: str) -> str:
    v = val.strip()
    if len(v) >= 2 and v[0] == v[-1] and v[0] in ("'", '"'):
        return v[1:-1]
    if " #" in v:
        v = v.split(" #", 1)[0].strip()
    return v


class EnvParser:
    @staticmethod
    def parse_dotenv(content: str) -> Dict[str, EnvEntry]:
        entries: Dict[str, EnvEntry] = {}
        for idx, raw in enumerate(content.splitlines(), start=1):
            line = raw.strip()
            if not line or line.startswith("#"):
                continue
            if line.startswith("export "):
                line = line[7:].strip()
            if "=" in line:
                k, v = line.split("=", 1)
                key = k.strip()
                entries[key] = EnvEntry(key, _strip_quotes(v), line_number=idx)
        return entries

    @classmethod
    def parse_file(cls, path: str | pathlib.Path) -> Dict[str, EnvEntry]:
        return cls.parse_dotenv(pathlib.Path(path).read_text(encoding="utf-8"))
