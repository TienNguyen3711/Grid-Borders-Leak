"""SQ3 inputs: GeoLife trajectories (one PLT file = one trajectory) of the merged persons, in km on a local plane.

Coordinates are projected around the SQ2 grid origin, so x, y are km east / north of (39.9 N, 116.4 E).
All three mechanisms read the same text format: "#i:" then ">0:x,y;x,y;...;" per trajectory.
"""
from __future__ import annotations

import random
from dataclasses import dataclass
from pathlib import Path

import numpy as np

from data_io.geo import BEIJING_BBOX, LocalProjection, in_bbox
from data_io.geolife import read_plt, user_files
from data_io.user_groups import load as load_groups

ORIGIN = (39.9, 116.4)
PROJ = LocalProjection(*ORIGIN)


def public_bounds_km(bbox=BEIJING_BBOX) -> tuple[float, float, float, float]:
    """(min_x, min_y, max_x, max_y) of the fixed Beijing box: a public domain, independent of the data."""
    x0, y0 = PROJ.to_xy(bbox[0], bbox[2])
    x1, y1 = PROJ.to_xy(bbox[1], bbox[3])
    return x0 / 1000, y0 / 1000, x1 / 1000, y1 / 1000


@dataclass(frozen=True)
class Traj:
    person: str
    xy: np.ndarray  # shape (n, 2), km


def _thin(points, thin_s: float):
    out, last = [], None
    for p in points:
        if last is None or (p.t - last).total_seconds() >= thin_s:
            out.append(p)
            last = p.t
    return out


def person_trajectories(person: str, members: list[str], thin_s: float = 60, min_points: int = 5) -> list[Traj]:
    """Trajectories of one person; files copied between member folders are kept once."""
    seen, out = set(), []
    for u in members:
        for f in user_files(u):
            pts = [p for p in read_plt(f) if in_bbox(p.lat, p.lon)]
            if not pts:
                continue
            key = (pts[0].t, pts[-1].t, len(pts))
            if key in seen:
                continue
            seen.add(key)
            pts = _thin(pts, thin_s)
            if len(pts) < min_points:
                continue
            xy = np.array([PROJ.to_xy(p.lat, p.lon) for p in pts]) / 1000.0
            out.append(Traj(person, xy))
    return out


def sample_dataset(n_persons: int, seed: int, thin_s: float = 60, min_points: int = 5,
                   max_per_person: int | None = None, exclude: set[str] = frozenset()) -> list[Traj]:
    groups = load_groups()
    persons = sorted(p for p in groups if p not in exclude)
    rnd = random.Random(seed)
    chosen = rnd.sample(persons, n_persons)
    out = []
    for p in sorted(chosen):
        ts = person_trajectories(p, groups[p], thin_s, min_points)
        if max_per_person is not None and len(ts) > max_per_person:
            ts = rnd.sample(ts, max_per_person)
        out.extend(ts)
    return out


def write_dat(trajs, path: Path, decimals: int = 4) -> Path:
    """Write the shared input format; accepts Traj objects or bare arrays."""
    with Path(path).open("w") as fh:
        for i, t in enumerate(trajs):
            xy = t.xy if isinstance(t, Traj) else np.asarray(t)
            fh.write(f"#{i}:\n>0:" + "".join(f"{x:.{decimals}f},{y:.{decimals}f};" for x, y in xy) + "\n")
    return Path(path)


def sample_tdrive(n_taxis: int, seed: int, thin_s: float = 60, min_points: int = 5) -> list[Traj]:
    """T-Drive: one random calendar day of each of n_taxis random taxis = one trajectory per user (PLAN.md 4b)."""
    import datetime as dt

    from serialize.snippets import TDRIVE_ROOT

    files = sorted(TDRIVE_ROOT.glob("*.txt"))
    rnd = random.Random(seed)
    rnd.shuffle(files)
    out = []
    for f in files:
        days: dict[str, list] = {}
        for ln in f.read_text(errors="replace").splitlines():
            r = ln.split(",")
            if len(r) == 4 and in_bbox(float(r[3]), float(r[2])):
                days.setdefault(r[1][:10], []).append((dt.datetime.fromisoformat(r[1]), float(r[3]), float(r[2])))
        usable = []
        for d in sorted(days):
            kept, last = [], None
            for t, lat, lon in sorted(days[d]):
                if last is None or (t - last).total_seconds() >= thin_s:
                    kept.append((lat, lon))
                    last = t
            if len(kept) >= min_points:
                usable.append(kept)
        if usable:
            out.append(Traj(f"taxi{f.stem}", np.array([PROJ.to_xy(*p) for p in rnd.choice(usable)]) / 1000.0))
        if len(out) == n_taxis:
            return out
    raise ValueError(f"only {len(out)} usable taxis")
