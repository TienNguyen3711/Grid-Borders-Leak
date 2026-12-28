"""AdaTrace (Gursoy et al., CCS 2018), released Java code at the commit pinned in configs/mechanisms.yaml.

Built from source (external/AdaTrace/src, the KD-tree sources inside kd.jar, and mechanisms/dp/java/AdaTraceDriver)
with JDK 17 against commons-math3-3.4.1.jar (SHA-1 checked against Maven Central in configs/mechanisms.yaml).
The shipped .class files are not used. Build: python -m mechanisms.dp.adatrace --build [--attacks]

AdaTrace seeds its generators from the clock, so `seed` cannot make a run reproducible; it is accepted for the
harness interface and ignored. Runs are independent, which is what the bound needs.
"""
from __future__ import annotations

import subprocess
import sys
import tempfile
from pathlib import Path

import numpy as np

from mechanisms.dp.data import write_dat

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1] / "external" / "AdaTrace"
BUILD = ROOT / "build_audit" / "classes"
JDK = Path("/opt/homebrew/opt/openjdk@17/bin")
CP = f"{BUILD}:{ROOT / 'commons-math3-3.4.1.jar'}"
# attacksON = true (PLAN.md section 4d): separate driver and build directory; the default path above is unchanged.
BUILD_ATTACKS = ROOT / "build_audit_attacks" / "classes"
CP_ATTACKS = f"{BUILD_ATTACKS}:{ROOT / 'commons-math3-3.4.1.jar'}"


def build(attacks: bool = False) -> None:
    import shutil
    import zipfile

    out = ROOT / ("build_audit_attacks" if attacks else "build_audit")
    shutil.rmtree(out, ignore_errors=True)
    (out / "classes").mkdir(parents=True)
    with zipfile.ZipFile(ROOT / "kd.jar") as z:
        z.extractall(out / "kdsrc", [n for n in z.namelist() if n.endswith(".java")])
    srcs = [*map(str, (ROOT / "src").glob("*.java")), *map(str, (ROOT / "src" / "expoimpl").glob("*.java")),
            *map(str, (out / "kdsrc").rglob("*.java")), str(HERE / "java" / ("AdaTraceDriverAttacks.java" if attacks else "AdaTraceDriver.java"))]
    subprocess.run([str(JDK / "javac"), "-nowarn", "-encoding", "UTF-8", "-cp", str(ROOT / "commons-math3-3.4.1.jar"),
                    "-d", str(out / "classes"), *srcs], check=True)


def read_dat(path: Path) -> list[np.ndarray]:
    out = []
    for line in Path(path).read_text().splitlines():
        if line.startswith(">"):
            pts = [p.split(",") for p in line[3:].strip().split(";") if p]
            out.append(np.array(pts, dtype=float).reshape(-1, 2))
    return out


def run_many(dataset, epsilon: float, n_runs: int, bounds=None, n_out: int | None = None,
             timeout: float | None = None, attacks: bool = False, seeds=None) -> list[list[np.ndarray]]:
    with tempfile.TemporaryDirectory() as tmp:
        tmp = Path(tmp)
        inp = write_dat(dataset, tmp / "input.dat", decimals=6)
        cmd = [str(JDK / "java"), "-cp", CP_ATTACKS if attacks else CP,
               "AdaTraceDriverAttacks" if attacks else "AdaTraceDriver", str(inp), repr(float(epsilon)), str(n_runs),
               str(tmp / "out_")]
        if bounds is not None:
            x0, y0, x1, y1 = bounds
            cmd += [repr(x0), repr(x1), repr(y0), repr(y1), str(len(dataset) if n_out is None else n_out)]
        elif n_out is not None:
            cmd += ["data", "data", "data", "data", str(n_out)]
        subprocess.run(cmd, check=True, capture_output=True, timeout=timeout)
        if attacks:
            stopped = [i for i in range(n_runs) if (tmp / f"out_{i}.dat").read_text().startswith("#stopped")]
            log_stopped(len(dataset), epsilon, stopped, n_runs, seeds)
        return [read_dat(tmp / f"out_{i}.dat") for i in range(n_runs)]


def log_stopped(n_in: int, epsilon: float, stopped: list[int], n_runs: int, seeds) -> None:
    """Append the runs that stopped (attacksON only) to $ADATRACE_STOPPED_LOG, one JSON line per JVM batch."""
    import json
    import os

    path = os.environ.get("ADATRACE_STOPPED_LOG")
    if path:
        row = {"n_in": n_in, "eps": float(epsilon), "runs": n_runs, "stopped": len(stopped),
               "stopped_seeds": [int(seeds[i]) for i in stopped] if seeds is not None else None}
        with open(path, "a") as fh:
            fh.write(json.dumps(row) + "\n")


def run(dataset, epsilon: float, seed: int, bounds=None, n_out: int | None = None,
        attacks: bool = False) -> list[np.ndarray]:
    return run_many(dataset, epsilon, 1, bounds, n_out, attacks=attacks, seeds=[seed])[0]


if __name__ == "__main__" and "--build" in sys.argv:
    build("--attacks" in sys.argv)
    print("built", BUILD_ATTACKS if "--attacks" in sys.argv else BUILD)


class Batch:
    """Picklable AdaTrace mechanism for audit.harness: `many` runs a block of seeds in one JVM."""

    def __init__(self, bounds=None, n_out: int | None = None, attacks: bool = False):
        self.bounds, self.n_out, self.attacks = bounds, n_out, attacks

    def __call__(self, dataset, epsilon: float, seed: int):
        return run(dataset, epsilon, seed, self.bounds, self.n_out, self.attacks)

    def many(self, dataset, epsilon: float, seeds):
        return run_many(dataset, epsilon, len(seeds), self.bounds, self.n_out, attacks=self.attacks, seeds=seeds)
