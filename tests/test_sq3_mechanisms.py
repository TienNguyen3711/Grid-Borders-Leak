"""SQ3 mechanism wrappers on synthetic random walks (offline; skipped when external/ code or the build is absent)."""
import unittest

import numpy as np

from mechanisms.dp import adatrace, ldptrace, privtrace

BOUNDS = (0.0, 0.0, 10.0, 10.0)


def walks(n=300, length=20, seed=0):
    rng = np.random.default_rng(seed)
    out = []
    for _ in range(n):
        xy = np.cumsum(rng.normal(0, 0.3, (length, 2)), axis=0) + rng.uniform(2, 8, 2)
        out.append(np.clip(xy, 0.01, 9.99))
    return out


def ok(test, out, n):
    test.assertEqual(len(out), n)
    for t in out:
        test.assertEqual(t.ndim, 2)
        test.assertEqual(t.shape[1], 2)
        test.assertFalse(np.isnan(t).any())


@unittest.skipUnless(ldptrace.CODE.exists(), "external/LDPTrace not cloned")
class LDPTrace(unittest.TestCase):
    def test_run_shape_and_seed(self):
        d = walks()
        a, b, c = ldptrace.run(d, 1.0, 1), ldptrace.run(d, 1.0, 1), ldptrace.run(d, 1.0, 2)
        ok(self, a, len(d))
        self.assertTrue(all(np.array_equal(x, y) for x, y in zip(a, b)))
        self.assertFalse(len(a) == len(c) and all(x.shape == y.shape and np.array_equal(x, y) for x, y in zip(a, c)))

    def test_public_bounds_and_n_out(self):
        out = ldptrace.run(walks(), 1.0, 0, bounds=BOUNDS, n_out=50)
        ok(self, out, 50)
        allp = np.vstack(out)
        self.assertTrue((allp >= 0).all() and (allp <= 10).all())

    def test_user_report_bits(self):
        gm = ldptrace.make_grid(BOUNDS)
        r = ldptrace.user_report(walks(1, 30)[0], 1.0, 0, gm, max_len=10)
        self.assertEqual(r["start"].shape, (36,))
        self.assertEqual(r["transitions"].shape, (288,))
        for k in ("length", "start", "end"):
            self.assertTrue(set(np.unique(r[k])) <= {0, 1})
        self.assertLessEqual(r["n_transition_reports"], 9)


@unittest.skipUnless((privtrace.ROOT / "main.py").exists(), "external/PrivTrace not cloned")
class PrivTrace(unittest.TestCase):
    def test_run_shape_and_seed(self):
        d = walks()
        a, b = privtrace.run(d, 1.0, 3), privtrace.run(d, 1.0, 3)
        ok(self, a, len(d))
        self.assertTrue(all(np.array_equal(x, y) for x, y in zip(a, b)))

    def test_public_bounds_and_n_out(self):
        ok(self, privtrace.run(walks(), 1.0, 0, bounds=BOUNDS, n_out=40), 40)


@unittest.skipUnless((adatrace.BUILD / "AdaTraceDriver.class").exists(), "AdaTrace not built")
class AdaTrace(unittest.TestCase):
    def test_run_many(self):
        outs = adatrace.run_many(walks(), 1.0, 3)
        self.assertEqual(len(outs), 3)
        for o in outs:
            ok(self, o, 300)

    def test_public_bounds_and_n_out(self):
        ok(self, adatrace.run(walks(), 1.0, 0, bounds=BOUNDS, n_out=40), 40)


if __name__ == "__main__":
    unittest.main()
