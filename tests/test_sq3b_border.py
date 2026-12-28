"""Audit 2 (border audit) helpers: margin canary, outlier / interior trajectories, outside-box score."""
import unittest

import numpy as np

from audit.pairs import CANARY_POINTS, OutsideBox, PublicGrid, bbox, interior_index, margin_canary, outlier_index
from audit.sq3b_run import inputs, settings
from mechanisms.dp.data import Traj


def _D():
    rng = np.random.default_rng(0)
    D = [Traj(f"p{i % 4}", rng.uniform([20, 10], [80, 90], size=(30, 2))) for i in range(40)]
    D.append(Traj("p9", np.array([[5.0, 50.0], [6.0, 51.0], [30.0, 50.0]])))  # sets the west edge alone
    return D


class BorderAuditTest(unittest.TestCase):
    def setUp(self):
        self.D = _D()
        self.pg = PublicGrid(0.0, 0.0, 100.0, 100.0)

    def test_margin_canary_outside_bbox_inside_public(self):
        c, side = margin_canary(self.D, self.pg)
        bx0, by0, bx1, by1 = bbox(self.D)
        self.assertEqual(len(c.xy), CANARY_POINTS)
        self.assertEqual(side, "east")  # margins: west 5, east ~20, south ~10, north ~10
        self.assertTrue((c.xy[:, 0] > bx1).all() and (c.xy[:, 0] <= 100).all())

    def test_outlier_and_interior(self):
        i_out, i_in = outlier_index(self.D), interior_index(self.D)
        self.assertEqual(i_out, 40)
        rest = [t for j, t in enumerate(self.D) if j != i_in]
        self.assertEqual(bbox(rest), bbox(self.D))

    def test_outside_box_score(self):
        s = OutsideBox((0, 0, 1, 1))
        self.assertEqual(s([np.array([[0.5, 0.5], [2, 0.5]]), np.array([[0.5, 0.5], [0.2, 0.2]])]), 0.25)
        self.assertEqual(s([]), 0.0)

    def test_inputs_and_settings(self):
        c, _ = margin_canary(self.D, self.pg)
        p = inputs(self.D, c, 40, 0)
        self.assertEqual([len(x) for x in p[("central", "N1")]], [41, 42])
        self.assertEqual([len(x) for x in p[("central", "N2")]], [40, 41])
        self.assertEqual([len(x) for x in p[("ldp", "N1")]], [41, 41])
        self.assertIs(p[("ldp", "N1")][1][0], c)
        neg, pos = p[("ldp", "N2")]
        self.assertTrue(np.array_equal(neg[40].xy, self.D[0].xy))
        self.assertGreater(bbox(neg)[0], bbox(pos)[0])
        self.assertEqual(len(settings()), 36)


if __name__ == "__main__":
    unittest.main()
