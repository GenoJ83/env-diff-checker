from typing import Dict, List, Any
from src.core.env_model import EnvEntry

class EnvDiffEngine:
    @staticmethod
    def compare(template: Dict[str, EnvEntry], actual: Dict[str, EnvEntry]) -> Dict[str, Any]:
        missing = [k for k in template if k not in actual]
        extra = [k for k in actual if k not in template]
        type_mismatches = []
        for k in template:
            if k in actual and template[k].inferred_type() != actual[k].inferred_type():
                type_mismatches.append(k)
        return {"missing_keys": missing, "extra_keys": extra, "type_mismatches": type_mismatches}
