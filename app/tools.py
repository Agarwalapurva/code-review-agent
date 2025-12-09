from typing import Dict, Any, Callable
import asyncio

# A simple registry: name -> function
TOOLS: Dict[str, Callable[..., Any]] = {}

def register_tool(name: str):
    def _decor(fn):
        TOOLS[name] = fn
        return fn
    return _decor


@register_tool("detect_smells")
async def detect_smells(code: str) -> Dict[str, Any]:
    
    await asyncio.sleep(0.1)  # simulate IO
    issues = 0
    issues += code.count("TODO")
    lines = code.splitlines()
    long_funcs = sum(1 for l in lines if len(l) > 120)
    issues += long_funcs
    return {"issues": issues, "lines": len(lines)}

@register_tool("check_complexity")
async def check_complexity(code: str) -> Dict[str, Any]:
   
    await asyncio.sleep(0.05)
    branches = code.count("if ") + code.count("elif ") + code.count("for ") + code.count("while ")
    funcs = code.count("def ")
    score = max(0, branches + funcs) / max(1, funcs) if funcs else branches
    return {"complexity_score": score}

@register_tool("suggest_improvements")
async def suggest_improvements(state: Dict[str, Any]) -> Dict[str, Any]:
    
    await asyncio.sleep(0.05)
    suggestions = []
    if state.get("issues", 0) > 0:
        suggestions.append("Fix TODOs and long lines.")
    if state.get("complexity_score", 0) > 5:
        suggestions.append("Refactor large functions; split responsibilities.")
    return {"suggestions": suggestions}
