"""Offscreen integration tests for the contour experiment and its controls."""

import io
import runpy
import unittest
from unittest.mock import patch

import matplotlib

matplotlib.use("Agg")
from matplotlib import pyplot as plt

from fourier.view import HeatView


class ViewTests(unittest.TestCase):
    """Use the same slider callbacks and entry point as the desktop window."""

    def tearDown(self):
        """Close all figures even if a test failed before the window opened."""
        plt.close("all")

    def test_slider_reverses_diffusion(self):
        """Restore the initial geometry after moving to a later time and back."""
        points = [0j, 1, 1 + 1j, 1j]
        view = HeatView(points)
        view.slider.set_val(.001)
        self.assertGreater(view.curve.get_xdata()[0], 0)
        self.assertEqual([label.get_text() for _, _, label in view.modes],
                         ["96.1%", "53.2%", "0.0%"])
        view.slider.set_val(0)
        restored = [complex(x, y) for x, y in zip(*view.curve.get_data(), strict=True)]
        for actual, expected in zip(restored, points + points[:1], strict=True):
            self.assertAlmostEqual(actual, expected)
        self.assertTrue(all(label.get_text() == "100.0%" for _, _, label in view.modes))

    def test_default_launch(self):
        """Load the original example and reach the desktop event loop."""
        with patch("sys.argv", ["fourier"]), patch.object(plt, "show") as show:
            runpy.run_module("fourier", run_name="__main__")
            show.assert_called_once()
            self.assertEqual(len(plt.gcf().axes), 3)

    def test_bad_image(self):
        """Show a short command-line error before creating a window."""
        with patch("sys.argv", ["fourier", "missing.png"]), patch("sys.stderr", new_callable=io.StringIO) as errors:
            with self.assertRaises(SystemExit) as exit_status:
                runpy.run_module("fourier", run_name="__main__")
            self.assertEqual(exit_status.exception.code, 2)
            self.assertIn("valid PNG", errors.getvalue())
            self.assertFalse(plt.get_fignums())
