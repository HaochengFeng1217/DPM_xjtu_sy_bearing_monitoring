"""Numerical reference checks and handoff failures that can silently skew evaluation."""
import csv
import shutil
import tempfile
import unittest
from pathlib import Path

import numpy as np

from scripts.bearing_data import FEATURE_COLUMNS, ROOT, load_inputs, validate_prepared
from scripts.extract_features import FS_HZ, N, rms_figure, snapshot_features


class FeatureTests(unittest.TestCase):
    def test_known_tones_and_offsets(self):
        t = np.arange(N) / FS_HZ
        # Integer cycles: 2 kHz is inside the band, 8 kHz is outside it.
        samples = np.column_stack((3 + 2 * np.sin(2 * np.pi * 2000 * t),
                                   -1 + 4 * np.cos(2 * np.pi * 8000 * t)))
        rms, kurtosis, power = snapshot_features(samples)
        np.testing.assert_allclose(rms, np.sqrt([11, 9]), rtol=1e-10)
        np.testing.assert_allclose(kurtosis, [1.5, 1.5], rtol=1e-10)
        np.testing.assert_allclose(power, [2.0, 0.0], rtol=1e-8, atol=1e-9)

    def test_shared_plot_scale_includes_both_channels(self):
        rows, _ = load_inputs()
        axes = rms_figure(rows).axes
        self.assertEqual(axes[0].get_ylim(), axes[1].get_ylim())
        for axis in axes:
            lower, upper = axis.get_ylim()
            for line in axis.lines:
                self.assertLessEqual(lower, min(line.get_ydata()))
                self.assertGreater(upper, max(line.get_ydata()))

    def test_constant_channel_is_not_assigned_kurtosis(self):
        with self.assertRaisesRegex(ValueError, "kurtosis"):
            snapshot_features(np.ones((N, 2)))


class HandoffTests(unittest.TestCase):
    def changed_table(self, name, edit):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        data = Path(tmp.name)
        for f in (ROOT / "data").glob("*.csv"):
            shutil.copy(f, data / f.name)
        path = data / name
        with path.open(newline="") as f:
            reader = csv.DictReader(f)
            columns, rows = reader.fieldnames, list(reader)
        edit(rows)
        with path.open("w", newline="") as f:
            writer = csv.DictWriter(f, fieldnames=columns)
            writer.writeheader()
            writer.writerows(rows)
        return data

    def test_published_handoff(self):
        summary = validate_prepared()
        self.assertEqual(sum(r[1] for r in summary), 616)
        rows, _ = load_inputs()
        self.assertIsInstance(rows[0]["elapsed_minutes"], int)
        self.assertTrue(all(isinstance(rows[0][k], float) for k in FEATURE_COLUMNS))
        self.assertNotIn("end_elapsed_minutes", rows[0])

    def test_valid_looking_folds_cannot_reuse_a_test_bearing(self):
        def edit(rows):
            for row in rows:
                if row["fold_id"] == "fold_2":
                    row["role"] = "test" if row["bearing_id"] == "Bearing1_1" else "train"
        with self.assertRaisesRegex(ValueError, "multiple folds"):
            validate_prepared(self.changed_table("folds.csv", edit))

    def test_rejects_count_used_as_final_minute(self):
        def edit(rows):
            rows[0]["end_elapsed_minutes"] = rows[0]["n_measurements"]
        with self.assertRaisesRegex(ValueError, "endpoint"):
            validate_prepared(self.changed_table("endpoints.csv", edit))

    def test_rejects_missing_minute_replaced_by_duplicate(self):
        def edit(rows):
            rows[1].update(rows[0])
        with self.assertRaisesRegex(ValueError, "measurement index"):
            validate_prepared(self.changed_table("features.csv", edit))


if __name__ == "__main__":
    unittest.main()
