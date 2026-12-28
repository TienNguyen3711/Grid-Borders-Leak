"""SQ1 building blocks: snippet controls, paired tests, Min-K%, and the transformers runner on a tiny cached model."""
import importlib.util
import math
import unittest

from data_io.geo import haversine_m
from serialize.snippets import Snippet, coords, rotate

GEO = ("39.9847023333333,116.318417,0,492,39744.1201851852,2008-10-23,02:53:04",
       "39.984683,116.318451,0,492,39744.1202546296,2008-10-23,02:53:10",
       "39.984686,116.318417,0,492,39744.1203125000,2008-10-23,02:53:15",
       "39.984688,116.318385,0,492,39744.1203703704,2008-10-23,02:53:20")
TD = ("1053,2008-02-05 06:58:10,116.78122,40.12912", "1053,2008-02-05 07:03:10,116.79123,40.13911",
      "1053,2008-02-05 07:13:11,116.80122,40.12312")


class Snippets(unittest.TestCase):
    def check(self, snip, ilat, ilon):
        ctrl = rotate(snip, 150)
        self.assertEqual(ctrl.variant, "control")
        for a, b in zip(snip.lines, ctrl.lines):
            fa, fb = a.split(","), b.split(",")
            self.assertEqual(len(fa), len(fb))
            for k in range(len(fa)):
                if k in (ilat, ilon):
                    self.assertEqual(len(fa[k].split(".")[1]), len(fb[k].split(".")[1]))  # same decimals
                else:
                    self.assertEqual(fa[k], fb[k])  # every other field unchanged
        self.assertNotEqual(snip.lines, ctrl.lines)
        o = [coords(snip.source, ln) for ln in snip.lines]
        c = [coords(snip.source, ln) for ln in ctrl.lines]
        for i in range(len(o) - 1):  # step lengths preserved up to rounding of the last decimal
            self.assertAlmostEqual(haversine_m(*o[i], *o[i + 1]), haversine_m(*c[i], *c[i + 1]), delta=3.0)

    def test_geolife_control(self):
        self.check(Snippet("geolife", "000/Trajectory/x.plt", 0, GEO), 0, 1)

    def test_tdrive_control(self):
        self.check(Snippet("tdrive", "1053.txt", 0, TD), 3, 2)

    def test_translate_keeps_increments_exactly(self):
        from decimal import Decimal
        from serialize.snippets import translate
        for snip, (ilat, ilon) in ((Snippet("geolife", "x", 0, GEO), (0, 1)), (Snippet("tdrive", "y", 0, TD), (3, 2))):
            ctrl = translate(snip, "0.0003", "-0.0007")
            for i in (ilat, ilon):
                o = [Decimal(ln.split(",")[i]) for ln in snip.lines]
                c = [Decimal(ln.split(",")[i]) for ln in ctrl.lines]
                self.assertEqual([b - a for a, b in zip(o, o[1:])], [b - a for a, b in zip(c, c[1:])])
                self.assertTrue(all(x != y for x, y in zip(o, c)))
                self.assertEqual({len(str(x).split(".")[1]) for x in o}, {len(str(x).split(".")[1]) for x in c})


class Stats(unittest.TestCase):
    def test_mcnemar(self):
        from contamination.stats import mcnemar_exact
        r = mcnemar_exact([(True, False)] * 1 + [(False, True)] * 4 + [(True, True)] * 3)
        self.assertEqual((r["original_only"], r["control_only"]), (1, 4))
        self.assertAlmostEqual(r["p"], 0.375)

    def test_permutation(self):
        from contamination.stats import paired_permutation
        self.assertGreater(paired_permutation([0.0] * 20)["p"], 0.9)
        self.assertLess(paired_permutation([1.0 + 0.01 * i for i in range(30)])["p"], 0.001)

    def test_min_k(self):
        from contamination.sq1 import min_k
        self.assertAlmostEqual(min_k([-1, -2, -3, -4, -5, -6, -7, -8, -9, -10]), -9.5)


@unittest.skipUnless(importlib.util.find_spec("torch") and importlib.util.find_spec("transformers"),
                     "needs the code/.venv with torch")
class TinyRunner(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        import os
        os.environ.setdefault("HF_HUB_OFFLINE", "1")
        from llm.hf_runner import Runner
        try:
            cls.r = Runner("hf-internal-testing/tiny-random-LlamaForCausalLM", device="cpu")
        except Exception as exc:  # not in the local cache
            raise unittest.SkipTest(f"tiny model unavailable: {exc}")

    def test_context_scores_only_text_tokens(self):
        text = "\n".join(GEO) + "\n"
        base = self.r.token_logprobs(text)
        ctx = self.r.token_logprobs(text, context="\n".join(TD) + "\n")
        self.assertEqual(len(base), len(self.r._ids(text)))
        self.assertEqual(len(base), len(ctx))
        self.assertTrue(all(x <= 0 for x in base if not math.isnan(x)))
        self.assertNotEqual(base, ctx)

    def test_continue_line_has_no_newline(self):
        self.assertNotIn("\n", self.r.continue_line("\n".join(GEO[:2]) + "\n", max_new_tokens=8))

    def test_early_stop_gives_the_same_line(self):
        for p in ("\n".join(GEO[:2]) + "\n", "\n".join(TD) + "\n", "\n".join(GEO[:3]) + "\n"):
            self.assertEqual(self.r.continue_line(p, max_new_tokens=24),
                             self.r.continue_line(p, max_new_tokens=24, stop_at_newline=False))



class TranslateDigits(unittest.TestCase):
    def test_tail_digits_and_decimals_kept(self):
        from serialize.snippets import translate
        s = Snippet("geolife", "x", 0, ("39.9847023333333,116.31845,0,492,39744.12,2008-10-23,02:53:04",))
        c = translate(s, "0.0003", "-0.0007").lines[0].split(",")
        self.assertEqual(c[0], "39.9850023333333")
        self.assertEqual(c[1], "116.31775")

    def test_tdrive_no_trailing_zeros_no_rounding(self):
        # T-Drive prints coordinates without trailing zeros; the first control version wrote 116.7810 and rounded
        # 3-decimal values (amendment 2026-11-25)
        from decimal import Decimal
        from serialize.snippets import translate
        s = Snippet("tdrive", "y", 0, ("1053,2008-02-05 06:58:10,116.7817,40.129", "1053,2008-02-05 07:03:10,116.79,40.1"))
        c = translate(s, "0.0003", "-0.0007").lines
        self.assertEqual(c[0].split(",")[2:], ["116.781", "40.1293"])
        self.assertEqual(c[1].split(",")[2:], ["116.7893", "40.1003"])
        for o, t in zip(s.lines, c):
            for i, d in ((2, "-0.0007"), (3, "0.0003")):
                self.assertEqual(Decimal(t.split(",")[i]) - Decimal(o.split(",")[i]), Decimal(d))  # exact shift
                self.assertFalse(t.split(",")[i].endswith("0"))


if __name__ == "__main__":
    unittest.main()
