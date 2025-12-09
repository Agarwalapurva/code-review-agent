from typing import Dict, Any
from threading import Lock

class InMemoryStorage:
    def __init__(self):
        self.graphs: Dict[str, Dict[str, Any]] = {}
        self.runs: Dict[str, Dict[str, Any]] = {}
        self.lock = Lock()

    def save_graph(self, graph_id: str, graph_def: Dict[str, Any]):
        with self.lock:
            self.graphs[graph_id] = graph_def

    def get_graph(self, graph_id: str):
        return self.graphs.get(graph_id)

    def save_run(self, run_id: str, run_obj: Dict[str, Any]):
        with self.lock:
            self.runs[run_id] = run_obj

    def get_run(self, run_id: str):
        return self.runs.get(run_id)

    def update_run(self, run_id: str, patch: Dict[str, Any]):
        with self.lock:
            run = self.runs.get(run_id)
            if not run:
                return
            run.update(patch)
            self.runs[run_id] = run

storage = InMemoryStorage()
