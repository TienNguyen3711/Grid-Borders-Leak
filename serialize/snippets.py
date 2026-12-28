"""SQ1 text units: raw-line snippets from GeoLife (PLT) and T-Drive files, and their rotated controls (N2).

A snippet is `n_lines` consecutive data lines copied verbatim from one file (the text a crawler would have seen).
Its control rotates the coordinates about the snippet's own centroid and keeps every other field and the number of
decimals of each coordinate, so the control has the same format, length and dynamics but has never been published.
At GeoLife sampling rates a 20-line snippet spans a few hundred metres, so the control stays in the same place
(same leading digits) and differs in the exact digits.
"""
from __future__ import annotations

import math
import random
from dataclasses import dataclass, replace
from decimal import Decimal
from pathlib import Path

from data_io.geo import LocalProjection
from data_io.geolife import DEFAULT_ROOT as GEOLIFE_ROOT

TDRIVE_ROOT = Path(__file__).resolve().parents[1] / "data" / "T-drive Taxi Trajectories" / "taxi_log_2008_by_id"
GEOLIFE_HEADER = ("Geolife trajectory\nWGS 84\nAltitude is in Feet\nReserved 3\n"
                  "0,2,255,My Track,0,0,2,8421376\n0\n")

# (lat index, lon index) of the coordinate fields in a comma-separated line
FIELDS = {"geolife": (0, 1), "tdrive": (3, 2)}


@dataclass(frozen=True)
class Snippet:
    source: str          # "geolife" or "tdrive"
    file: str            # path relative to the dataset root
    offset: int          # index of the first data line in the file
    lines: tuple[str, ...]
    variant: str = "original"
    angle_deg: float = 0.0

    @property
    def text(self) -> str:
        return "\n".join(self.lines) + "\n"


def _data_lines(source: str, path: Path) -> list[str]:
    with path.open(encoding="utf-8", errors="replace") as fh:
        lines = [ln.rstrip("\r\n") for ln in fh]
    return [ln for ln in (lines[6:] if source == "geolife" else lines) if ln.strip()]


def sample(source: str, n: int, n_lines: int = 20, seed: int = 0, root: Path | None = None,
           exclude: frozenset[str] = frozenset()) -> list[Snippet]:
    """n snippets from distinct files chosen uniformly at random; random start offset inside each file.
    Files whose path relative to the root is in `exclude` are skipped (confirmatory run: the pilots' files)."""
    root = root or (GEOLIFE_ROOT if source == "geolife" else TDRIVE_ROOT)
    files = sorted(root.glob("*/Trajectory/*.plt") if source == "geolife" else root.glob("*.txt"))
    rng = random.Random(seed)
    rng.shuffle(files)
    out = []
    for f in files:
        if str(f.relative_to(root)) in exclude:
            continue
        lines = _data_lines(source, f)
        if len(lines) < n_lines:
            continue
        off = rng.randrange(0, len(lines) - n_lines + 1)
        out.append(Snippet(source, str(f.relative_to(root)), off, tuple(lines[off:off + n_lines])))
        if len(out) == n:
            break
    return out


def _decimals(s: str) -> int:
    return len(s.split(".")[1]) if "." in s else 0


def rotate(snippet: Snippet, angle_deg: float) -> Snippet:
    """The control: coordinates rotated about the snippet centroid, decimals and all other fields unchanged."""
    ilat, ilon = FIELDS[snippet.source]
    rows = [ln.split(",") for ln in snippet.lines]
    lats, lons = [float(r[ilat]) for r in rows], [float(r[ilon]) for r in rows]
    proj = LocalProjection(sum(lats) / len(lats), sum(lons) / len(lons))
    c, s = math.cos(math.radians(angle_deg)), math.sin(math.radians(angle_deg))
    out = []
    for r, lat, lon in zip(rows, lats, lons):
        x, y = proj.to_xy(lat, lon)
        nlat, nlon = proj.to_latlon(c * x - s * y, s * x + c * y)
        r = list(r)
        r[ilat] = f"{nlat:.{_decimals(r[ilat])}f}"
        r[ilon] = f"{nlon:.{_decimals(r[ilon])}f}"
        out.append(",".join(r))
    return replace(snippet, lines=tuple(out), variant="control", angle_deg=round(angle_deg, 2))


def translate(snippet: Snippet, dlat: str, dlon: str) -> Snippet:
    """SQ1 control: add an exact decimal offset (e.g. "0.0003") to every coordinate, in decimal arithmetic.

    GeoLife coordinate strings have 4 to 13 decimals, repeating tails (...3333333) and no trailing zeros. With an
    offset that has at most 4 decimals, every digit after the 4th decimal, the number of decimals and the
    line-to-line increments stay exactly as in the original; only the leading digits up to the 4th decimal change.
    Rotation and float arithmetic destroy that digit structure, which a model can pick up in context whatever its
    training data (calibration with GPT-2, results/20261124_sq1_calibration_gpt2_*).

    Both datasets print coordinates without trailing zeros (T-Drive: 0.14% of 1.38 M values end in 0), so the sum is
    printed the same way. Amendment 2026-11-25: the first version kept the original number of decimals for T-Drive,
    which produced trailing zeros (5/200 control values, 0/200 originals) and rounded values with fewer than 4
    decimals; all three pilot models then scored T-Drive originals higher, OLMo 2 included, whose corpus does not
    hold the rows (PLAN.md). The sum is now exact (no rounding) and trailing zeros are stripped for both sources.
    """
    ilat, ilon = FIELDS[snippet.source]
    out = []
    for ln in snippet.lines:
        r = ln.split(",")
        for i, d in ((ilat, Decimal(dlat)), (ilon, Decimal(dlon))):
            x = str(Decimal(r[i]) + d)  # exact: Decimal addition keeps every digit, never rounds here
            if "." in x:
                x = x.rstrip("0").rstrip(".")
            r[i] = x
        out.append(",".join(r))
    return replace(snippet, lines=tuple(out), variant="control_translate", angle_deg=0.0)


def coords(source: str, line: str) -> tuple[float, float] | None:
    ilat, ilon = FIELDS[source]
    f = line.split(",")
    try:
        return float(f[ilat]), float(f[ilon])
    except (IndexError, ValueError):
        return None
