from fastapi import FastAPI, WebSocket, BackgroundTasks, HTTPException
from .schemas import GraphDef, CreateGraphResp, RunRequest, RunResp, RunStateResp
from .storage import storage
from .utils import gen_id
from .engine import Engine, register_node
from . import workflows
from .tools import TOOLS
import asyncio

app = FastAPI(title="Mini Workflow Engine")

engine = Engine()

register_node("extract_functions")(workflows.node_extract_functions)
register_node("check_complexity")(workflows.node_check_complexity)
register_node("detect_issues")(workflows.node_detect_issues)
register_node("suggest_improvements")(workflows.node_suggest_improvements)


@app.post("/graph/create", response_model=CreateGraphResp)
async def create_graph(graph: GraphDef):
    graph_id = gen_id("g_")
    storage.save_graph(graph_id, graph.model_dump())
    return {"graph_id": graph_id}

@app.post("/graph/run", response_model=RunResp)
async def run_graph(req: RunRequest, background_tasks: BackgroundTasks):
    graph = storage.get_graph(req.graph_id)
    if not graph:
        raise HTTPException(status_code=404, detail="graph not found")
    run_id = gen_id("r_")
    
    async_run = req.async_run
   
    async def noop_cb(msg, rid, state):
        # store log to run object
        run = storage.get_run(rid)
        if run is None:
            return
        run["log"].append(msg)
        run["state"] = state
        storage.save_run(rid, run)

    if async_run:
        
        async def _bg():
            try:
                await engine.run_graph(req.graph_id, req.initial_state or {}, run_id, log_callback=noop_cb)
            except Exception as e:
                print("Run error:", e)
        background_tasks.add_task(asyncio.create_task, _bg())
        
        storage.save_run(run_id, {"run_id": run_id, "graph_id": req.graph_id, "state": req.initial_state or {}, "log": [], "status": "running"})
        return {"run_id": run_id, "final_state": None, "log": ["started async run"]}
    else:
        res = await engine.run_graph(req.graph_id, req.initial_state or {}, run_id, log_callback=noop_cb)
        return {"run_id": run_id, "final_state": res["state"], "log": res["log"]}

@app.get("/graph/state/{run_id}", response_model=RunStateResp)
def get_run_state(run_id: str):
    run = storage.get_run(run_id)
    if not run:
        raise HTTPException(status_code=404, detail="run not found")
    return {"run_id": run_id, "state": run.get("state", {}), "log": run.get("log", []), "status": run.get("status","unknown")}

# WebSocket endpoint to stream logs
@app.websocket("/ws/{run_id}")
async def websocket_run(ws: WebSocket, run_id: str):
    await ws.accept()
    try:
        while True:
            await asyncio.sleep(0.5)
            run = storage.get_run(run_id)
            if not run:
                await ws.send_json({"error": "run not found"})
                break
            await ws.send_json({"state": run.get("state"), "log": run.get("log"), "status": run.get("status")})
            if run.get("status") in ("finished", "error"):
                break
    except Exception:
        pass
    finally:
        await ws.close()
