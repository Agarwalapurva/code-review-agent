from typing import Dict, Any
from .tools import TOOLS
import asyncio

async def node_extract_functions(state: Dict[str, Any], params: Dict[str, Any]):
    """
    pretend to extract functions from code.
    We expect initial_state to include "code" key.
    """
    code = state.get("code", "")
    
    funcs = []
    for block in code.split("def ")[1:]:
        header, *rest = block.split("\n")
        name = header.split("(")[0].strip()
        body = "\n".join(rest)
        funcs.append({"name": name, "body": body})
    state["functions"] = funcs
    state["extracted"] = True
    return {"msg": f"extracted {len(funcs)} functions"}

async def node_check_complexity(state: Dict[str, Any], params: Dict[str, Any]):
    
    code = state.get("code", "")
    tool = TOOLS.get("check_complexity")
    if tool is None:
        return {"error": "tool missing"}
    res = await tool(code)
    state["complexity_score"] = res.get("complexity_score", 0)
    return {"msg": f"complexity_score={state['complexity_score']}"}

async def node_detect_issues(state: Dict[str, Any], params: Dict[str, Any]):
    tool = TOOLS.get("detect_smells")
    if tool is None:
        return {"error": "tool missing"}
    res = await tool(state.get("code", ""))
    # merge issues count
    state["issues"] = res.get("issues", 0)
    state["lines"] = res.get("lines", 0)
    return {"msg": f"issues={state['issues']}, lines={state['lines']}"}

async def node_suggest_improvements(state: Dict[str, Any], params: Dict[str, Any]):
    tool = TOOLS.get("suggest_improvements")
    if tool is None:
        return {"error": "tool missing"}
    res = await tool(state)
    state["suggestions"] = res.get("suggestions", [])
    
    issues = state.get("issues", 0)
    complexity = state.get("complexity_score", 0)
    
    quality = max(0.0, 1.0 - (issues * 0.1) - (min(complexity,10) * 0.05))
    state["quality_score"] = quality
    return {"msg": f"quality_score={quality}"}
