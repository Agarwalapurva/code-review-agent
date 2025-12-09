import uuid
from typing import Any, Dict

def gen_id(prefix: str = "") -> str:
    return f"{prefix}{uuid.uuid4().hex[:8]}"

def eval_condition(cond: Dict[str, Any], state: Dict[str, Any]) -> bool:
    """
    Evaluate a very small condition structure of form:
      {"key":"quality_score","op":"<","value":0.8}
    Supported ops: ==, !=, <, <=, >, >=, in
    """
    if not cond:
        return True
    key = cond.get("key")
    op = cond.get("op")
    val = cond.get("value")
    if key is None or op is None:
        return False
    
    def get_from_state(k):
        parts = k.split(".")
        cur = state
        for p in parts:
            if isinstance(cur, dict) and p in cur:
                cur = cur[p]
            else:
                return None
        return cur
    lhs = get_from_state(key)
    if op == "==":
        return lhs == val
    if op == "!=":
        return lhs != val
    if op == "<":
        try:
            return lhs < val
        except Exception:
            return False
    if op == "<=":
        try:
            return lhs <= val
        except Exception:
            return False
    if op == ">":
        try:
            return lhs > val
        except Exception:
            return False
    if op == ">=":
        try:
            return lhs >= val
        except Exception:
            return False
    if op == "in":
        try:
            return lhs in val
        except Exception:
            return False
    return False
