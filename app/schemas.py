from pydantic import BaseModel, Field
from typing import Dict, List, Any, Optional

class EdgeCond(BaseModel):
    key: Optional[str] = None    
    op: Optional[str] = None    
    value: Optional[Any] = None

class Edge(BaseModel):
    next: str
    cond: Optional[EdgeCond] = None

class NodeDef(BaseModel):
    name: str
    fn: str
    params: Optional[Dict[str, Any]] = None

class GraphDef(BaseModel):
    nodes: List[NodeDef]
    edges: Dict[str, List[Edge]] = Field(default_factory=dict)
    start: str

class CreateGraphResp(BaseModel):
    graph_id: str

class RunRequest(BaseModel):
    graph_id: str
    initial_state: Optional[Dict[str, Any]] = Field(default_factory=dict)
    async_run: Optional[bool] = False

class RunResp(BaseModel):
    run_id: str
    final_state: Optional[Dict[str, Any]] = None
    log: Optional[List[str]] = None

class RunStateResp(BaseModel):
    run_id: str
    state: Dict[str, Any]
    log: List[str]
    status: str  # running | finished | error
