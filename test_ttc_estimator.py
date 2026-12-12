import math
import unittest
from src.ttc_estimator import ScaleRateTTCEstimator


class TestScaleRateTTCEstimator(unittest.TestCase):
    def test_expanding_box_produces_finite_ttc(self) -> None:
        est = ScaleRateTTCEstimator(alpha=1.0, min_growth_px_s=5.0)
        self.assertEqual(est.update(1, 100.0, 0.0), math.inf)
        ttc = est.update(1, 150.0, 1.0)
        self.assertAlmostEqual(ttc, 3.0, places=2)

    def test_pitch_jolt_holds_previous_ttc(self) -> None:
        est = ScaleRateTTCEstimator(alpha=1.0, min_growth_px_s=5.0, pitch_limit=0.65)
        est.update(1, 100.0, 0.0)
        prev_ttc = est.update(1, 150.0, 1.0)
        held = est.update(1, 300.0, 2.0, gyro_pitch_rad_s=1.2)
        self.assertEqual(held, prev_ttc)


if __name__ == "__main__":
    unittest.main()
