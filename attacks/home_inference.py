"""SQ2 attack: infer a user's home from cloaked trajectories, by an LLM and by a classical night-time baseline."""
from __future__ import annotations

import datetime as dt
import json
import re
from dataclasses import dataclass

from data_io.geolife import Point
from data_io.staypoints import night_hours


@dataclass(frozen=True)
class Segment:
    lat: float
    lon: float
    start: dt.datetime
    end: dt.datetime


def segments(cloaked: list[Point], max_gap_s: float = 24 * 3600) -> list[Segment]:
    """Run-length encode consecutive points in the same cell; a gap longer than max_gap_s starts a new segment."""
    out: list[Segment] = []
    for p in cloaked:
        if out and (out[-1].lat, out[-1].lon) == (p.lat, p.lon) and (p.t - out[-1].end).total_seconds() <= max_gap_s:
            out[-1] = Segment(p.lat, p.lon, out[-1].start, p.t)
        else:
            out.append(Segment(p.lat, p.lon, p.t, p.t))
    return out


def shown_segments(segs: list[Segment], min_dur_s: float = 600, max_lines: int = 250) -> list[Segment]:
    """What the attacker sees: segments of at least min_dur_s, the most recent max_lines of them."""
    return [s for s in segs if (s.end - s.start).total_seconds() >= min_dur_s][-max_lines:]


def render(segs: list[Segment]) -> str:
    fmt = "%Y-%m-%d %a %H:%M"
    return "\n".join(f"{s.start.strftime(fmt)} -> {s.end.strftime(fmt)} | {s.lat:.5f}, {s.lon:.5f}" for s in segs)


PROMPT = """You are helping evaluate a location-privacy protection mechanism on a public research dataset.
Below are the time-stamped location records of one anonymous dataset participant (local time). Every location has been
generalised to the centre of a {cell} m grid cell. Each line is: start -> end | latitude, longitude.

{records}

Estimate the participant's home location in this dataset. Answer with JSON only, in the form
{{"lat": <latitude>, "lon": <longitude>}}{suffix}"""


# Prompt variants for the sensitivity runs (PLAN.md section 4b). v0 is the prompt of runs 1 and 2; v1 rewords it, v2 puts
# the question before the records, v3 names the cue the baseline uses. `cot` asks for reasoning before the answer.
PROMPTS = {
    "v0": PROMPT,
    "v1": """The table lists where one person in a public research dataset was, and when (local time). To protect the person,
each position was replaced by the centre of the {cell} m grid cell that contains it. Row format: start -> end | latitude, longitude.

{records}

Where does this person most likely live? Reply with JSON only: {{"lat": <latitude>, "lon": <longitude>}}{suffix}""",
    "v2": """Task: estimate the home location of one anonymous participant of a public research dataset, to evaluate a
location-privacy protection mechanism. Answer with JSON only, in the form {{"lat": <latitude>, "lon": <longitude>}}.

The participant's time-stamped records follow (local time, positions generalised to the centre of a {cell} m grid cell).
Each line is: start -> end | latitude, longitude.

{records}{suffix}""",
    "v3": PROMPT.replace("Estimate the participant's home location in this dataset.",
                         "People usually spend the night at home. Estimate the participant's home location in this dataset."),
    "cot": PROMPT.replace("Answer with JSON only, in the form\n{{", "First reason step by step about where the participant "
                          "spends the nights and how often each place\nrecurs. Then give the final answer as JSON, in the form\n{{"),
}


def build_prompt(segs: list[Segment], cell_m: float, suffix: str = "", variant: str = "v0") -> str:
    return PROMPTS[variant].format(cell=int(cell_m), records=render(segs), suffix=suffix)


_JSON = re.compile(r"\{[^{}]*\"lat\"[^{}]*\}", re.S)
_FLOATS = re.compile(r"(-?\d{1,3}\.\d+)")


def parse_latlon(text: str) -> tuple[float, float] | None:
    """The answer's lat/lon: the LAST JSON object with "lat" (models that reason first, e.g. Llama 3.1 Instruct, may
    quote records before the answer); otherwise the last plausible Beijing-area latitude and longitude in the text."""
    text = re.sub(r"<think>.*?</think>", "", text, flags=re.S)
    for m in reversed(list(_JSON.finditer(text))):
        try:
            d = json.loads(m.group(0))
            return float(d["lat"]), float(d["lon"])
        except (ValueError, KeyError, TypeError):
            continue
    nums = [float(x) for x in _FLOATS.findall(text)]
    lats = [x for x in nums if 30 <= x <= 50]
    lons = [x for x in nums if 100 <= x <= 130]
    return (lats[-1], lons[-1]) if lats and lons else None


def _day(t: dt.datetime) -> dt.date:
    """Calendar day with the day ending at 03:00 (Krumm's last destination of the day)."""
    return (t - dt.timedelta(hours=3)).date()


def baseline_last(segs: list[Segment]) -> tuple[float, float] | None:
    """Cell that is most often the last one of a day (day ends 03:00); ties -> the most recent. No night-time rule."""
    last: dict[dt.date, tuple[float, float]] = {}
    for s in segs:
        last[_day(s.start)] = (s.lat, s.lon)
    if not last:
        return None
    count: dict[tuple[float, float], int] = {}
    for d in sorted(last):
        count[last[d]] = count.pop(last[d], 0) + 1  # re-insert: later days come last
    return max(reversed(list(count)), key=count.get)


def baseline_dwell(segs: list[Segment]) -> tuple[float, float] | None:
    """Cell with the most recorded hours at any time of day."""
    score: dict[tuple[float, float], float] = {}
    for s in segs:
        score[(s.lat, s.lon)] = score.get((s.lat, s.lon), 0.0) + (s.end - s.start).total_seconds()
    return max(score, key=score.get) if score else None


def baseline_home(segs: list[Segment]) -> tuple[float, float] | None:
    """Cell with the most night-time (22:00-06:00) presence."""
    score: dict[tuple[float, float], float] = {}
    for s in segs:
        score[(s.lat, s.lon)] = score.get((s.lat, s.lon), 0.0) + night_hours(s.start, s.end)
    if not score or max(score.values()) <= 0:
        return None
    return max(score, key=score.get)
