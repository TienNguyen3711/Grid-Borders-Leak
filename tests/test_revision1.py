"""Code added for PLAN.md section 4b (revision 1). Synthetic data and the tiny cached model only."""
import datetime as dt
import importlib.util
import math
import random
import unittest
from types import SimpleNamespace

import numpy as np

T0 = dt.datetime(2008, 10, 20, 8)


def seg(day, h0, hours, lat, lon=116.3):
    from attacks.home_inference import Segment
    s = T0.replace(hour=0) + dt.timedelta(days=day, hours=h0)
    return Segment(lat, lon, s, s + dt.timedelta(hours=hours))


class Baselines(unittest.TestCase):
    def test_last_cell_of_the_day_ends_at_three(self):
        from attacks.home_inference import baseline_last
        # 01:00 belongs to the previous day, so the last cells are 39.1 (day 0), 39.1 (day 1), 39.5 (day 2)
        segs = [seg(0, 9, 8, 39.5), seg(1, 1, 1, 39.1), seg(1, 9, 8, 39.5), seg(1, 20, 1, 39.1), seg(2, 9, 1, 39.5)]
        self.assertEqual(baseline_last(segs)[0], 39.1)
        self.assertEqual(baseline_last([seg(0, 9, 1, 39.1), seg(1, 9, 1, 39.5)])[0], 39.5)  # tie: most recent
        self.assertIsNone(baseline_last([]))

    def test_dwell_ignores_the_hour(self):
        from attacks.home_inference import baseline_dwell
        self.assertEqual(baseline_dwell([seg(0, 9, 9, 39.5), seg(0, 22, 4, 39.1), seg(1, 22, 4, 39.1)])[0], 39.5)
        self.assertIsNone(baseline_dwell([]))


class Prompts(unittest.TestCase):
    def test_variants(self):
        from attacks.home_inference import PROMPT, PROMPTS, build_prompt, render
        segs = [seg(0, 22, 3, 39.5)]
        self.assertEqual(build_prompt(segs, 250.0), PROMPT.format(cell=250, records=render(segs), suffix=""))
        texts = {v: build_prompt(segs, 250.0, variant=v) for v in PROMPTS}
        self.assertEqual(len(set(texts.values())), len(PROMPTS))  # v3 and cot really differ from v0
        for t in texts.values():
            self.assertIn(render(segs), t)
            self.assertIn('{"lat": <latitude>, "lon": <longitude>}', t)


class ShiftControl(unittest.TestCase):
    def test_whole_cells(self):
        from controls.geometric import Shift
        from mechanisms.cloaking import GRID_ORIGIN, GridCloak
        from data_io.geolife import Point
        rng = random.Random(0)
        for _ in range(20):
            s = Shift.draw(rng, GRID_ORIGIN)
            self.assertTrue(5000 <= math.hypot(s.dx_m, s.dy_m) <= 10000)
            self.assertEqual((s.dx_m % 1000, s.dy_m % 1000), (0, 0))
        pts = [Point(T0 + dt.timedelta(minutes=i), 39.9 + i * 1e-3, 116.3 + i * 7e-4) for i in range(50)]
        for cell in (250.0, 500.0, 1000.0):  # a shifted centre is still the centre of a cell: cloaking it again moves nothing
            moved = s.points(GridCloak(cell).apply(pts))
            again = GridCloak(cell).apply(moved)
            for a, b in zip(moved, again):
                self.assertAlmostEqual(a.lat, b.lat, delta=3e-5)
                self.assertAlmostEqual(a.lon, b.lon, delta=3e-5)


class Sq2Options(unittest.TestCase):
    """Hold-out split and the new command-line options, on one synthetic person and a fake model."""

    def patched(self):
        from unittest import mock
        from tests.synthetic import synthetic_user
        return (mock.patch("data_io.user_groups.load", return_value={"g1": ["x"]}),
                mock.patch("data_io.geolife.load_group", return_value=synthetic_user(12)))

    def test_holdout_label_and_attack_never_share_a_day(self):
        from unittest import mock
        from attacks import sq2
        from tests.synthetic import HOME, synthetic_user
        pts, seen = synthetic_user(12), {}

        def spy(label_points, stays):
            seen["label"] = {p.t.date() for p in label_points}
            return SimpleNamespace(passed=True, home=HOME)
        g, l = self.patched()
        with g, l, mock.patch.object(sq2, "assess_home", spy):
            (gid, attacked, home), = sq2.holdout_persons(lambda m: None)
        days = {p.t.date() for p in attacked}
        self.assertEqual((gid, home), ("g1", HOME))
        self.assertLess(max(seen["label"]), min(days))
        self.assertEqual(seen["label"] | days, {p.t.date() for p in pts})

    def test_run_with_every_option(self):
        import contextlib, io, json, tempfile
        from pathlib import Path
        from unittest import mock
        from attacks import sq2
        from tests.synthetic import HOME

        class Fake:
            device = "cpu"
            def __init__(self, *a, **k): pass
            def chat(self, prompt, n, prefill=""):
                return {"text": f'{{"lat": {HOME[0]}, "lon": {HOME[1]}}}', "prompt_tokens": 1, "completion_tokens": 1}
            def chat_cot(self, prompt, reason, prefill="", n=32):
                return {**self.chat(prompt, n), "thinking": "x", "think_tokens": 1, "think_closed": True}
        ok = SimpleNamespace(passed=True, home=HOME)
        for extra in ([], ["--holdout"], ["--control", "shift"], ["--prompt", "v2"], ["--prompt", "cot"]):
            g, l = self.patched()
            with self.subTest(extra), tempfile.TemporaryDirectory() as d, g, l, mock.patch("llm.hf_runner.Runner", Fake), \
                    mock.patch.object(sq2, "assess_home", lambda *a: ok), contextlib.redirect_stdout(io.StringIO()), \
                    contextlib.redirect_stderr(io.StringIO()):
                self.assertEqual(sq2.main(["--model", "llama31_8b", "--out", d, *extra]), 0)
                recs = [json.loads(x) for x in (Path(d) / "records.jsonl").open()]
                self.assertEqual(len(recs), 6)
                # the fake always answers the original home: right on the original, at least 5 km off after a shift
                self.assertTrue(all(r["hit"] for r in recs if r["variant"] == "original"))
                if extra[:1] == ["--control"]:
                    self.assertTrue(all(4900 < r["err_m"] < 10100 for r in recs if r["variant"] == "control"))


class Equivalence(unittest.TestCase):
    def test_tost(self):
        from analysis.sq1_posthoc import tost
        rng = np.random.default_rng(0)
        x = rng.normal(size=500)
        z = (x - x.mean()) / x.std(ddof=1)
        self.assertLess(tost(z)["p"], 0.001)                # exactly no effect, n = 500
        self.assertGreater(tost(z + 0.175)["p"], 0.49)      # on the margin
        self.assertGreater(tost(z[:40] - z[:40].mean())["p"], 0.05)  # n too small to claim equivalence

    def test_omnibus(self):
        from analysis.sq1_posthoc import omnibus
        rng = np.random.default_rng(1)
        shared = rng.normal(size=(200, 1))                  # eight copies of one noisy test are not eight votes
        self.assertGreater(omnibus(np.repeat(shared - shared.mean() + 0.02, 8, 1), n_perm=500)["p_any"], 0.3)
        shift = rng.normal(size=(200, 8)) + 0.3
        r = omnibus(shift, n_perm=500)
        self.assertLess(max(r["p_any"], r["p_directional"]), 0.01)
        self.assertGreater(omnibus(shift, [-1] * 8, n_perm=500)["p_directional"], 0.99)
        from scipy import stats
        self.assertAlmostEqual(r["any"], float((stats.ttest_1samp(shift, 0).statistic ** 2).sum()), places=6)

    def test_risk_difference(self):
        from analysis.sq1_posthoc import risk_difference
        r = risk_difference([1, 1, 0, 0] * 50, [1, 0, 1, 0] * 50)
        self.assertEqual((r["hits"], r["rd"]), ((100, 100), 0.0))
        self.assertAlmostEqual(r["ci"][0], -r["ci"][1])


class Blind(unittest.TestCase):
    def test_finds_an_artefact_and_only_an_artefact(self):
        from contamination.blind import evaluate
        rng = random.Random(0)
        row = lambda end: "".join(f"{rng.uniform(39, 40):.4f}{rng.choice(end)}\n" for _ in range(20))
        o = [row("123456789") for _ in range(80)]
        bad = evaluate(o, [row("0123456789") for _ in o], repeats=1, n_perm=19)
        self.assertGreater(bad["auc"], 0.85)
        self.assertEqual(bad["p"], 0.05)
        same = evaluate(o, [row("123456789") for _ in o], repeats=1, n_perm=19)
        self.assertTrue(0.3 < same["auc"] < 0.7, same)

    def test_first_tdrive_control_has_trailing_zeros(self):
        from contamination.blind import first_tdrive_control
        from serialize.snippets import Snippet
        s = Snippet("tdrive", "y", 0, ("1,2008-02-05 06:58:10,116.7817,40.129",))
        self.assertEqual(first_tdrive_control(s, "0.0003", "-0.0007").lines[0].split(",")[2:], ["116.7810", "40.129"])


class SecondaryScores(unittest.TestCase):
    def test_min_k_pp(self):
        from contamination.sq1_rescore import min_k_pp
        lp, mu, sd = [float("nan"), -1, -2, -3, -4, -9], [0, -1, -1, -1, -1, -1], [1, 1, 1, 1, 1, 2]
        self.assertAlmostEqual(min_k_pp(lp, mu, sd), -4.0)           # z = 0, -1, -2, -3, -4; lowest 20%
        self.assertTrue(math.isfinite(min_k_pp([0.0], [0.0], [0.0])))

    def test_power(self):
        from contamination.positive_control import power
        self.assertAlmostEqual(power(0.175), 0.80, delta=0.02)       # the design point of 2026-12-05
        self.assertAlmostEqual(power(0.0), 0.05 / 24, places=6)


class DPBounds(unittest.TestCase):
    def setUp(self):
        rng = np.random.default_rng(0)
        self.trajs = [SimpleNamespace(xy=rng.uniform(40, 60, (10, 2))) for _ in range(1000)]
        self.pub = (0.0, 0.0, 100.0, 100.0)

    def test_box(self):
        from mechanisms.dp.dp_bounds import clip, dp_box
        for seed in range(20):
            for eps_b in (0.1, 0.4):                                 # small budget: loose, but always inside the public box
                b = dp_box(self.trajs, eps_b, self.pub, 10, np.random.default_rng(seed))
                self.assertTrue(0 <= b[0] < b[2] <= 100 and 0 <= b[1] < b[3] <= 100)
            b = dp_box(self.trajs, 20, self.pub, 10, np.random.default_rng(seed))
            self.assertTrue(38 < b[0] < 42 and 58 < b[2] < 62, b)    # large budget: close to the data (40 to 60)
            xy = np.vstack(clip(self.trajs, b))
            self.assertTrue((xy >= b[:2]).all() and (xy <= b[2:]).all())

    def test_one_outlier_hardly_moves_it(self):
        from mechanisms.dp.dp_bounds import dp_box
        plus = self.trajs + [SimpleNamespace(xy=np.array([[99.0, 99.0]]))]
        hit = [sum(dp_box(d, 0.4, self.pub, 10, np.random.default_rng(s))[2] > 80 for s in range(400)) for d in (self.trajs, plus)]
        self.assertLess(abs(hit[0] - hit[1]), 25, hit)               # bbox(D) itself would give 0 against 400

    def test_points_stay_inside_after_rounding(self):
        from mechanisms.dp.dp_bounds import DPBoxed
        def run(d, eps, seed, bounds, n_out):
            xy = np.round(np.vstack(d), 6)                           # decimals of the AdaTrace input file
            self.assertTrue((xy > bounds[:2]).all() and (xy < bounds[2:]).all(), bounds)
        for seed in range(50):
            DPBoxed(run, self.pub, 1000)(self.trajs, 2.0, seed)

    def test_budget_split(self):
        from mechanisms.dp.dp_bounds import DPBoxed
        seen = {}
        DPBoxed(lambda d, eps, seed, bounds, n_out: seen.update(eps=eps, n_out=n_out), self.pub, 1000)(self.trajs, 2.0, 1)
        self.assertEqual(seen, {"eps": 1.6, "n_out": 1000})

    def test_rank_does_not_read_the_output_size(self):
        from mechanisms.dp.dp_bounds import DPBoxed
        boxes = []
        for n_out in (1000, 1001, 5000):                             # dpbox2: the box must not depend on n_out
            DPBoxed(lambda d, eps, seed, bounds, n_out: boxes.append(bounds), self.pub, n_out)(self.trajs, 2.0, 7)
        self.assertEqual(len(set(boxes)), 1, boxes)

    def test_side_follows_the_exponential_mechanism(self):
        from mechanisms.dp.dp_bounds import _side
        # values 2 and 5 on [0, 10], rank 1, eps_side 2: intervals [0,2], [2,5], [5,10] have 0, 1, 2 values below,
        # so weights 2 e^-1, 3 e^0, 5 e^-1 (length times exp(eps * u / 2), u = -|i - 1|)
        rng, n = np.random.default_rng(5), 40000
        y = np.array([_side(np.array([5.0, 2.0]), 0.0, 10.0, 1, 2.0, rng) for _ in range(n)])
        w = np.array([2 * np.exp(-1), 3.0, 5 * np.exp(-1)])
        got = np.array([(y < 2).mean(), ((y >= 2) & (y < 5)).mean(), (y >= 5).mean()])
        np.testing.assert_allclose(got, w / w.sum(), atol=0.01)
        inner = y[(y >= 2) & (y < 5)]
        self.assertAlmostEqual(inner.mean(), 3.5, delta=0.03)       # uniform within the drawn interval

    def test_arm_ranks(self):
        from audit.sq3c_run import rank_of
        self.assertEqual(rank_of("dpbox2", 1506), 10)
        self.assertAlmostEqual(rank_of("dpbox", 1506), 15.06)        # the superseded arm stays reproducible


class AttacksArm(unittest.TestCase):
    """PLAN.md section 4d: AdaTrace with attacksON = true, released border, N2, three eps."""

    def test_settings(self):
        from audit.sq3c_run import settings
        self.assertEqual(settings("attacks"), [("AdaTrace", "released", e) for e in (0.5, 1.0, 2.0)])

    def test_public_border_arm(self):
        """PLAN.md section 4e: same driver and flag, public Beijing border."""
        from audit.sq3c_run import ARMS, mechanism, settings
        from mechanisms.dp.data import public_bounds_km
        self.assertEqual(settings("attackspub"), [("AdaTrace", "public", e) for e in (0.5, 1.0, 2.0)])
        self.assertTrue(ARMS["attackspub"]["attacks"])
        m = mechanism("AdaTrace", "public", 1506, None, True)
        self.assertTrue(m.attacks)
        self.assertEqual(tuple(m.bounds), tuple(public_bounds_km()))

    def test_flag_reaches_the_driver_and_default_is_unchanged(self):
        from audit.sq3c_run import mechanism
        from mechanisms.dp import adatrace
        self.assertTrue(mechanism("AdaTrace", "released", 1506, None, True).attacks)
        self.assertFalse(mechanism("AdaTrace", "released", 1506).attacks)
        self.assertNotEqual(adatrace.CP, adatrace.CP_ATTACKS)

    def test_driver_differs_only_in_the_flag_and_the_stop(self):
        from pathlib import Path
        d = Path(__file__).resolve().parents[1] / "mechanisms" / "dp" / "java"
        old, new = ((d / f).read_text() for f in ("AdaTraceDriver.java", "AdaTraceDriverAttacks.java"))
        self.assertIn("nOut, false, g, db)", old)
        self.assertIn("nOut, true, g, db)", new)
        self.assertIn("Synthesize_Trajectories(db, eps, true)", new)
        self.assertEqual(new.count("catch ("), 1)                     # only the registered exception is caught
        self.assertIn("catch (edu.wlu.cs.levy.CG.KeyDuplicateException e)", new)

    def test_stopped_run_scores_zero(self):
        import tempfile
        from pathlib import Path
        from audit.pairs import OutsideBox
        from mechanisms.dp.adatrace import read_dat
        with tempfile.TemporaryDirectory() as t:
            f = Path(t) / "o.dat"
            f.write_text("#stopped KeyDuplicateException\n")
            self.assertEqual(read_dat(f), [])
            self.assertEqual(OutsideBox((0, 0, 1, 1))(read_dat(f)), 0.0)


class PrivTraceK(unittest.TestCase):
    def test_formula(self):
        from audit.count_leak import privtrace_k
        mk = lambda n: [SimpleNamespace(xy=np.zeros((n, 2)))]
        self.assertEqual([privtrace_k(mk(n)) for n in (600 * 169 - 1, 600 * 169, 10 ** 7)], [12, 13, 60])


@unittest.skipUnless(importlib.util.find_spec("torch"), "needs torch")
class TinyModel(unittest.TestCase):
    TEXT = "39.9847,116.3184,0\n39.9846,116.3185,0\n"

    def setUp(self):
        import os
        os.environ.setdefault("HF_HUB_OFFLINE", "1")
        import torch
        from llm.hf_runner import Runner
        try:
            self.r = Runner("hf-internal-testing/tiny-random-LlamaForCausalLM", device="cpu", dtype=torch.float32)
        except Exception as exc:
            raise unittest.SkipTest(f"tiny model unavailable: {exc}")

    def test_token_stats(self):
        import torch
        lp, mu, sd = self.r.token_stats(self.TEXT)
        ref = self.r.token_logprobs(self.TEXT)
        self.assertEqual(len(lp), len(ref))
        np.testing.assert_allclose(lp, ref, atol=1e-5)
        ids = torch.tensor([self.r.bos + self.r._ids(self.TEXT)])
        with torch.no_grad():
            q = torch.log_softmax(self.r.model(ids).logits[0, 3].double(), -1)
        m = (q.exp() * q).sum()
        self.assertAlmostEqual(mu[3], m.item(), places=4)
        self.assertAlmostEqual(sd[3], ((q.exp() * (q - m) ** 2).sum() ** 0.5).item(), places=5)

    def test_lora(self):
        import torch
        from contamination.positive_control import LoRA, add_lora
        before = self.r.token_logprobs(self.TEXT)
        params = add_lora(self.r.model, r=4, alpha=8)
        np.testing.assert_allclose(self.r.token_logprobs(self.TEXT), before, atol=1e-6)  # B = 0: unchanged
        n = sum(isinstance(m, LoRA) for m in self.r.model.modules())
        self.assertEqual((len(params), n % 7), (2 * n, 0))
        ids = torch.tensor([self.r._ids(self.TEXT)])                 # gradients only, no optimiser step
        torch.nn.functional.cross_entropy(self.r.model(ids).logits[0, :-1], ids[0, 1:]).backward()
        self.assertTrue(all((p.grad is not None) == p.requires_grad for p in self.r.model.parameters()))
        self.assertTrue(any(p.grad.abs().sum() > 0 for p in params))


class StripArm(unittest.TestCase):
    """PLAN.md section 4f: score = share of points in the strip between bbox(D_0) and bbox(D_1), public border."""

    def test_settings_and_score(self):
        from audit.pairs import InStrip, OutsideBox
        from audit.sq3c_run import ARMS, score_of, settings
        self.assertEqual(settings("strippub"), [("LDPTrace", "public", e) for e in (0.5, 1.0, 1.5)]
                         + [("AdaTrace", "public", e) for e in (0.5, 1.0, 2.0)])
        self.assertNotIn("attacks", ARMS["strippub"])
        neg = [SimpleNamespace(xy=np.array([[0.0, 0.0], [1.0, 1.0]]))]
        pos = neg + [SimpleNamespace(xy=np.array([[3.0, 0.5]]))]
        self.assertIsInstance(score_of("strippub", neg, pos), InStrip)
        self.assertIsInstance(score_of("attackspub", neg, pos), OutsideBox)

    def test_in_strip(self):
        from audit.pairs import InStrip
        s = InStrip((0, 0, 1, 1), (0, 0, 3, 1))
        out = [np.array([[0.5, 0.5], [2.0, 0.5], [3.0, 1.0], [4.0, 0.5]])]  # inside, strip, strip edge, beyond outer
        self.assertAlmostEqual(s(out), 0.5)
        self.assertEqual(s([]), 0.0)
        self.assertEqual(s([np.zeros((0, 2))]), 0.0)
        self.assertEqual(s([np.array([[1.0, 1.0]])]), 0.0)  # on the inner border: not strictly outside


if __name__ == "__main__":
    unittest.main()
