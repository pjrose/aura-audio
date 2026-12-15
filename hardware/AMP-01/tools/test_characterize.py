"""Generated waveforms exercise the mathematics only."""
from pathlib import Path
from tempfile import TemporaryDirectory
import math
import unittest

from characterize import reference, required_storage, shutdown, transient, warning


class CaptureTests(unittest.TestCase):
    def setUp(self):
        directory = TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.path = Path(directory.name)/"test.csv"

    def collapse(self, detect=40, reset=90, quiet=140, unsafe=180):
        with self.path.open("w", encoding="ascii") as f:
            print("time_us,warning,detect,reset_n,quiet,unsafe", file=f)
            for t in range(-10, 241, 10):
                bits = (t >= 0, t >= detect, t < reset, t >= quiet, t >= unsafe)
                print(t, *map(int, bits), sep=",", file=f)

    def test_combined_worst_edges(self):
        self.collapse()
        r = shutdown(self.path, 1, 15)
        self.assertEqual((r["detection_max_us"], r["assertion_max_us"]), (52, 62))
        self.assertEqual(r["guarded_margin_min_us"], 13)
        self.assertTrue(r["within_timing_targets_only"])
        self.assertFalse(shutdown(self.path, 1, 28)["within_timing_targets_only"])

    def test_stock_warning_screen(self):
        self.path.write_text("time_us,warning,unsafe\n-1,0,0\n0,1,0\n500,1,0\n501,1,1\n")
        result = warning(self.path, 2, 40, 255)
        self.assertEqual(result["guarded_margin_min_us"], 1)
        self.assertTrue(result["candidate_has_headroom_only"])
        self.assertFalse(warning(self.path, 2, 40, 256)["candidate_has_headroom_only"])
        self.path.write_text("time_us,warning,unsafe\n0,0,0\n10,0,1\n20,1,1\n")
        self.assertLess(warning(self.path, 0, 0, 1)["warning_min_us"], 0)

    def test_late_reset_or_insufficient_rails(self):
        for kwargs in [dict(detect=90, reset=110), dict(reset=130), dict(unsafe=70)]:
            self.collapse(**kwargs)
            self.assertFalse(shutdown(self.path, 0, 0)["within_timing_targets_only"])

    def test_bad_edges(self):
        for kwargs in [dict(reset=30), dict(unsafe=300), dict(quiet=90)]:
            self.collapse(**kwargs)
            with self.assertRaises(ValueError):
                shutdown(self.path, 0, 0)
        self.collapse()
        with self.path.open("a") as f:
            print("250,1,1,1,1,1", file=f)
        with self.assertRaises(ValueError):
            shutdown(self.path, 0, 0)

    def test_bipolar_transient(self):
        self.path.write_text("time_us,v_diff_v\n0,-2\n12,2\n15,2\n")
        r = transient(self.path, 4, 1)
        self.assertAlmostEqual(r["energy_J"], 7e-6)
        self.assertEqual(r["total_above_level_us"], 9)
        self.assertEqual(r["mean_V"], 0.4)

    def test_invalid_record(self):
        for row in ["1,NaN", "1,inf", "0,1", "1,2,3", "1,"]:
            self.path.write_text("time_us,v_diff_v\n0,0\n"+row)
            with self.assertRaises(ValueError):
                transient(self.path, 8, 0.1)

    def test_nominal_rc_and_storage(self):
        self.assertGreater(min(reference()["R57_C82_to_0p3_us"]), 100)
        self.assertAlmostEqual(required_storage(1, 0.8, 5, 3, 0.8, 0.5), 1/10.24)
        for low in [6, 5, math.nan]:
            with self.assertRaises(ValueError):
                required_storage(1, 1, 5, low, 1, 0.5)


if __name__ == "__main__":
    unittest.main()
