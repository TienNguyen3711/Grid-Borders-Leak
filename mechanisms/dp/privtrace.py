"""PrivTrace (Wang et al., USENIX Security 2023), released code at the commit pinned in configs/mechanisms.yaml.

The wrapper repeats the steps of external/PrivTrace/main.py in process, with the trajectories passed in memory
instead of read from datasets/. The authors' code is not edited. Two shims:
  * `np.int` (removed in numpy 1.24) is restored as the builtin int, which is what it aliased;
  * the global numpy / random state is seeded per run, since the code draws from np.random.

Released behaviour is the default. Two options change it, for the audit design to decide:
  bounds=None      grid border from the min / max of the data (as released; not private)
  bounds=(x0,y0,x1,y1)  fixed public border
  n_out=None       output as many trajectories as the input (as released; reveals |D|)
  n_out=k          output k trajectories
"""
from __future__ import annotations

import contextlib
import io
import random
import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[2] / "external" / "PrivTrace"
DEFAULT_PARTITION = (0.2, 0.4, 0.4)  # parameter_setter.py default
_loaded = False


def _load():
    global _loaded
    if _loaded:
        return
    if not hasattr(np, "int"):
        np.int = int  # numpy < 1.24 alias used by the released code
    sys.path.insert(0, str(ROOT))
    _loaded = True


def run(dataset, epsilon: float, seed: int, bounds=None, n_out: int | None = None,
        epsilon_partition=DEFAULT_PARTITION, quiet: bool = True) -> list[np.ndarray]:
    _load()
    from config.parameter_carrier import ParameterCarrier
    from data_preparation.trajectory import Trajectory
    from data_preparation.trajectory_set import TrajectorySet
    from discretization.get_discretization import DisData
    from discretization.grid import Grid
    from generator.state_trajectory_generation import StateGeneration
    from generator.to_real_translator import RealLocationTranslator
    from primarkov.build_markov_model import ModelBuilder

    np.random.seed(seed % 2**32)
    random.seed(seed)
    pc = ParameterCarrier({"dataset_file_name": None, "total_epsilon": float(epsilon),
                           "epsilon_partition": np.array(epsilon_partition, dtype=float),
                           "trajectory_number_to_generate": -1 if n_out is None else int(n_out)})
    tr_set = TrajectorySet()
    for t in dataset:
        tr = Trajectory()
        tr.trajectory_array = np.array(getattr(t, "xy", t), dtype=float)
        tr_set.add_trajectory(tr)

    orig_border = Grid.border
    if bounds is not None:
        x0, y0, x1, y1 = bounds

        def fixed_border(self, trajectory_set1):
            self.give_border(np.array([y1, y0, x0, x1]), direction1="all")  # north, south, west, east

        Grid.border = fixed_border
    out = io.StringIO()
    try:
        with contextlib.redirect_stdout(out) if quiet else contextlib.nullcontext():
            grid = DisData(pc).get_discrete_data(tr_set)
            mb = ModelBuilder(pc)
            mo = mb.build_model(grid, tr_set)
            mo = ModelBuilder(pc).filter_model(tr_set, grid, mo)
            st = StateGeneration(pc).generate_tra(mo)
            real = RealLocationTranslator(pc).translate_trajectories(grid, st)
    finally:
        Grid.border = orig_border
    return [np.asarray(t, dtype=float).reshape(-1, 2) for t in real]
