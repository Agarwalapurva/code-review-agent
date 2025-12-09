from typing import Dict, Any, Callable, List
import asyncio
from .utils import eval_condition, gen_id
from .storage import storage
from .schemas import GraphDef
import inspect

# Node registry: node name -> function
NODE_REGISTRY: Dict[str, Callable[..., Any]] = {}

def register_node(name: str):
    def _d(fn):
        NODE_REGISTRY[name] = fn
        return fn
    return _d

class Engine:
    def __init__(self):
        self.node_registry = NODE_REGISTRY

    async def run_graph(self, graph_id: str, initial_state: Dict[str, Any], run_id: str, log_callback=None):
        graph = storage.get_graph(graph_id)
        if not graph:
            raise ValueError("graph not found")
        g = GraphDef.model_validate(graph)
        state = dict(initial_state or {})
        run_obj = {
            "run_id": run_id,
            "graph_id": graph_id,
            "state": state,
            "log": [],
            "status": "running"
        }
        storage.save_run(run_id, run_obj)
        current = g.start
        max_steps = 500  # safety cap
        steps = 0

        try:
            while current and steps < max_steps:
                steps += 1
                
                node_defs = {n.name: n for n in g.nodes}
                if current not in node_defs:
                    msg = f"Node {current} not in graph definitions"
                    run_obj["log"].append(msg)
                    break
                node_def = node_defs[current]
                node_fn_name = node_def.fn
                node_fn = self.node_registry.get(node_fn_name)
                if node_fn is None:
                    run_obj["log"].append(f"Node function {node_fn_name} not registered")
                    break

                
                run_obj["log"].append(f"START {current}")
                if log_callback:
                    await maybe_call(log_callback, f"START {current}", run_id, state)

                try:
                    res = await maybe_call(node_fn, state, node_def.params or {})
                    run_obj["log"].append(f"DONE {current}: {res}")
                    if log_callback:
                        await maybe_call(log_callback, f"DONE {current}: {res}", run_id, state)
                except Exception as e:
                    run_obj["log"].append(f"ERROR in {current}: {str(e)}")
                    run_obj["status"] = "error"
                    storage.update_run(run_id, {"state": state, "log": run_obj["log"], "status": run_obj["status"]})
                    raise

                # next node 
                next_candidates = g.edges.get(current, [])
                chosen_next = None
                for edge in next_candidates:
                    cond = edge.cond.model_dump() if edge.cond else None
                    if not cond or eval_condition(cond, state):
                        chosen_next = edge.next
                        break
                # update 
                storage.update_run(run_id, {"state": state, "log": run_obj["log"], "status": "running"})
                current = chosen_next

            if steps >= max_steps:
                run_obj["log"].append("MAX_STEPS_REACHED")
                run_obj["status"] = "error"
            else:
                run_obj["status"] = "finished"
            storage.update_run(run_id, {"state": state, "log": run_obj["log"], "status": run_obj["status"]})
            return {"state": state, "log": run_obj["log"], "status": run_obj["status"]}
        except Exception as exc:
            storage.update_run(run_id, {"state": state, "log": run_obj["log"], "status": "error"})
            raise

async def maybe_call(fn, *args, **kwargs):
    if inspect.iscoroutinefunction(fn):
        return await fn(*args, **kwargs)
    else:
       
        loop = asyncio.get_event_loop()
        return await loop.run_in_executor(None, lambda: fn(*args, **kwargs))
