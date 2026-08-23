from typing import Dict
from src.core.env_model import EnvEntry

class EnvParser:
    @staticmethod
    def parse_dotenv(content: str) -> Dict[str, EnvEntry]:
        entries = {}
        for line in content.splitlines():
            line = line.strip()
            if not line or line.startswith("#"): continue
            if "=" in line:
                k, v = line.split("=", 1)
                entries[k.strip()] = EnvEntry(k.strip(), v.strip())
        return entries
