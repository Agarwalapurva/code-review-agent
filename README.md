Mini Workflow Engine (FastAPI)

This project implements a minimal workflow/graph execution engine with FastAPI.
It supports nodes, edges, shared state, branching, looping, and includes a sample Code Review workflow.

Features:
-Workflow engine with nodes and edges
-Shared state passed between nodes
-Conditional branching
-Looping
-Tool registry
-FastAPI endpoints

Example workflow (Code Review Mini-Agent)

How to Run:
-python -m venv .venv
-source .venv/bin/activate     
-pip install -r requirements.txt
-python -m uvicorn app.main:app --reload --port 8000


Open API docs: http://127.0.0.1:8000/docs

Example Graph JSON (POST /graph/create)
{
  "start": "extract",
  "nodes": [
    { "name": "extract", "fn": "extract_functions" },
    { "name": "complexity", "fn": "check_complexity" },
    { "name": "issues", "fn": "detect_issues" },
    { "name": "suggest", "fn": "suggest_improvements" }
  ],
  "edges": {
    "extract": [{ "next": "complexity" }],
    "complexity": [{ "next": "issues" }],
    "issues": [{ "next": "suggest" }],
    "suggest": [
      { "next": "complexity", "cond": { "key": "quality_score", "op": "<", "value": 0.8 } },
      { "next": "", "cond": { "key": "quality_score", "op": ">=", "value": 0.8 } }
    ]
  }
}

Running Workflow (POST /graph/run)
{
  "graph_id": "your_graph_id",
  "initial_state": {
    "code": "def foo():\n..
  },
  "async_run": false
}

Output:
-final_state
-log
-run_id