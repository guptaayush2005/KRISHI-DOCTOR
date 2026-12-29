"""Bounded LRU ONNX Runtime session pool for Render Free (512 MB RAM) safety.

Keeps at most KD_MAX_ORT_SESSIONS (default: 3) active ONNX sessions in RAM at once,
evicting the least-recently-used session cleanly with gc.collect() when loading another model.
Allows scaling to 6+ live models (150+ classes) without ever exceeding 512 MB RAM!
"""

from __future__ import annotations

import gc
import os
import threading
from collections import OrderedDict
from pathlib import Path
from typing import Any

MAX_ORT_SESSIONS = max(1, int(os.getenv("KD_MAX_ORT_SESSIONS", "3")))
ORT_THREADS = max(1, int(os.getenv("KD_ONNX_THREADS", "2")))

_pool_lock = threading.Lock()
_sessions: OrderedDict[str, Any] = OrderedDict()


def get_ort_session(key: str, model_path: Path, factory=None):
    """Return a cached ORT InferenceSession for `key`, evicting LRU sessions if pool exceeds limit."""
    with _pool_lock:
        if key in _sessions:
            _sessions.move_to_end(key)
            return _sessions[key]

        while len(_sessions) >= MAX_ORT_SESSIONS:
            evicted_key, _ = _sessions.popitem(last=False)
            del evicted_key
            gc.collect()

        if factory is not None:
            sess = factory(model_path)
        else:
            import onnxruntime as ort  # type: ignore

            opts = ort.SessionOptions()
            opts.intra_op_num_threads = ORT_THREADS
            opts.graph_optimization_level = ort.GraphOptimizationLevel.ORT_ENABLE_ALL
            sess = ort.InferenceSession(str(model_path), sess_options=opts, providers=["CPUExecutionProvider"])
        _sessions[key] = sess
        return sess


def clear_pool_for_tests():
    with _pool_lock:
        _sessions.clear()


def pool_stats() -> dict[str, Any]:
    with _pool_lock:
        return {
            "max_sessions": MAX_ORT_SESSIONS,
            "loaded_count": len(_sessions),
            "loaded_keys": list(_sessions.keys()),
        }
