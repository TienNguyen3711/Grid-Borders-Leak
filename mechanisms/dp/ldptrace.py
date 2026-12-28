"""LDPTrace (Du et al., VLDB 2023), released code at the commit pinned in configs/mechanisms.yaml.

external/LDPTrace/LDPTrace/code/main.py is a script (it parses argv, reads a file and runs the evaluation at import).
The wrapper takes its function definitions verbatim from the source with `ast`, executes them in a namespace that
holds the globals they use (grid_map, args, logger), and calls them as the script's synthesis block does. The
authors' code is not edited; the global numpy / random state is seeded per run.

Two entry points:
  run(dataset, eps, seed)            the whole synthesis (central view of the synthetic database)
  user_report(traj, eps, seed, ...)  what one user sends to the server (local view; the LDP audit of Section 3.7)

Released behaviour is the default: the grid spans the min / max of the data (`dataset_stats`). With
bounds=(x0, y0, x1, y1) a fixed public grid is used instead.
"""
from __future__ import annotations

import ast
import random
import sys
from argparse import Namespace
from pathlib import Path

import numpy as np

CODE = Path(__file__).resolve().parents[2] / "external" / "LDPTrace" / "LDPTrace" / "code"
FUNCS = ("convert_raw_to_grid", "convert_grid_to_raw", "estimate_max_length", "update_markov_prob",
         "generate_markov_matrix", "sample_start_point", "sample_length", "sample_markov_next",
         "generate_synthetic_database")
DEFAULTS = {"grid_num": 6, "max_len": 0.9}  # parse.py defaults
_ns = None


class _Quiet:
    def info(self, *a, **k):
        pass


def _namespace() -> dict:
    global _ns
    if _ns is None:
        sys.path.insert(0, str(CODE))
        import grid
        import ldp
        import map_func
        import trajectory
        from typing import List, Tuple, Dict

        tree = ast.parse((CODE / "main.py").read_text())
        defs = [n for n in tree.body if isinstance(n, ast.FunctionDef) and n.name in FUNCS]
        assert {d.name for d in defs} == set(FUNCS), "main.py changed: function set differs"
        ns = {"np": np, "ldp": ldp, "map_func": map_func, "trajectory": trajectory, "GridMap": grid.GridMap,
              "Grid": grid.Grid, "List": List, "Tuple": Tuple, "Dict": Dict, "logger": _Quiet()}
        exec(compile(ast.Module(body=defs, type_ignores=[]), str(CODE / "main.py"), "exec"), ns)
        _ns = ns
    return _ns


def _grid_map(raw, bounds, grid_num):
    ns = _namespace()
    if bounds is None:
        xs = [p[0] for t in raw for p in t]
        ys = [p[1] for t in raw for p in t]
        bounds = (min(xs), min(ys), max(xs), max(ys))  # as dataset_stats() in the released script
    return ns["GridMap"](grid_num, *bounds)


def _raw(dataset):
    return [[(float(x), float(y)) for x, y in np.asarray(getattr(t, "xy", t))] for t in dataset]


def run(dataset, epsilon: float, seed: int, bounds=None, grid_num: int = DEFAULTS["grid_num"],
        max_len: float = DEFAULTS["max_len"], n_out: int | None = None) -> list[np.ndarray]:
    ns = _namespace()
    np.random.seed(seed % 2**32)
    random.seed(seed)
    db = _raw(dataset)
    random.shuffle(db)
    ns["args"] = Namespace(max_len=max_len, epsilon=epsilon, grid_num=grid_num)
    ns["grid_map"] = _grid_map(db, bounds, grid_num)
    grid_db = ns["convert_raw_to_grid"](db)
    # the --re_syn block of main.py
    length_server, quantile = ns["estimate_max_length"](grid_db, epsilon / 10)
    servers = ns["update_markov_prob"](grid_db, 9 * epsilon / 10, max_len=quantile)
    mat = ns["generate_markov_matrix"](servers[0].adjusted_data, servers[1].adjusted_data, servers[2].adjusted_data)
    syn = ns["generate_synthetic_database"](length_server.adjusted_data, mat, len(db) if n_out is None else n_out)
    return [np.asarray(t, dtype=float) for t in ns["convert_grid_to_raw"](syn)]


def make_grid(bounds, grid_num: int = DEFAULTS["grid_num"]):
    return _namespace()["GridMap"](grid_num, *bounds)


def user_report(traj, epsilon: float, seed: int, grid_map, max_len: int) -> dict:
    """The reports of ONE user, produced by the released client code (estimate_max_length and update_markov_prob
    on a database holding only this user). Each server then holds exactly this user's bit vectors: summed over the
    user's transition reports, which is post-processing of what the server receives. `n_transition_reports` is the
    number of transition reports the user sends; whether the audit may see it is a design decision."""
    ns = _namespace()
    np.random.seed(seed % 2**32)
    random.seed(seed)
    ns["args"] = Namespace(max_len=1.0)
    ns["grid_map"] = grid_map
    g = ns["convert_raw_to_grid"](_raw([traj]))
    length_server, _ = ns["estimate_max_length"](g, epsilon / 10)
    trans, start, end = ns["update_markov_prob"](g, 9 * epsilon / 10, max_len=max_len)
    return {"length": length_server.aggregated_data.copy(), "start": start.aggregated_data.copy(),
            "end": end.aggregated_data.copy(), "transitions": trans.aggregated_data.copy(),
            "n_transition_reports": int(trans.n), "grid_cells": [c.index for c in g[0]]}
