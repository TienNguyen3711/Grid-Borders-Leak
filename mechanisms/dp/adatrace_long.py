"""AdaTrace for the DP-border arm: the released code without its limit of 100 Markov steps (java/AdaTraceDriverLong.java).

Compiled into its own folder, so the classes used by audits 1 and 2 stay as they are.
Build (after mechanisms.dp.adatrace --build): .venv/bin/python -m mechanisms.dp.adatrace_long --build
"""
from __future__ import annotations

import subprocess
import sys
import tempfile
from pathlib import Path

import numpy as np

from mechanisms.dp.adatrace import CP, HERE, JDK, ROOT, read_dat
from mechanisms.dp.data import write_dat

OUT = ROOT / "build_audit_long"


def build() -> None:
    OUT.mkdir(exist_ok=True)
    subprocess.run([str(JDK / "javac"), "-nowarn", "-encoding", "UTF-8", "-cp", CP, "-d", str(OUT),
                    str(HERE / "java" / "AdaTraceDriverLong.java")], check=True)


def run(dataset, epsilon: float, seed: int, bounds, n_out: int, info: dict | None = None) -> list[np.ndarray]:
    """One run; `seed` is ignored, as in mechanisms.dp.adatrace."""
    x0, y0, x1, y1 = map(float, bounds)
    with tempfile.TemporaryDirectory() as tmp:
        inp = write_dat(dataset, Path(tmp) / "input.dat", decimals=6)
        r = subprocess.run([str(JDK / "java"), "-cp", f"{OUT}:{CP}", "AdaTraceDriverLong", str(inp), repr(float(epsilon)), "1",
                            f"{tmp}/out_", repr(x0), repr(x1), repr(y0), repr(y1), str(n_out)], capture_output=True, text=True)
        if r.returncode:
            raise RuntimeError(f"AdaTraceDriverLong: {r.stderr[:1500]}")
        if info is not None:
            info["longest"] = int(r.stdout.split()[-1])
        return read_dat(Path(tmp) / "out_0.dat")


if __name__ == "__main__" and "--build" in sys.argv:
    build()
    print("built", OUT)
