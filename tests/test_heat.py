"""Analytic checks for the periodic Fourier heat solver."""

from math import cos, exp, tau
import unittest

from fourier.heat import diffuse, retention


class HeatTests(unittest.TestCase):
    """Check diffusion against known solutions and conserved quantities."""

    def test_initial_condition(self):
        """Recover each input value at time zero without changing the source."""
        samples = [1j, 2, 4 - 1j, -7, 0, 4, 2, 3j]
        original = samples.copy()
        for value, expected in zip(diffuse(samples, 0), original, strict=True):
            self.assertAlmostEqual(value, expected, delta=1e-12)
        self.assertEqual(samples, original)

    def test_two_modes(self):
        """Compare two cosine modes with the exact decay at each sample."""
        time = 0.002
        angles = [tau * j / 32 for j in range(32)]
        samples = [3 + cos(x) + cos(4 * x) for x in angles]
        slow, fast = exp(-tau**2 * time), exp(-(4 * tau)**2 * time)
        self.assertLess(fast, slow)
        for x, value in zip(angles, diffuse(samples, time), strict=True):
            self.assertAlmostEqual(value, 3 + slow * cos(x) + fast * cos(4 * x), delta=1e-12)

    def test_center_and_equilibrium(self):
        """Preserve both coordinate means and converge to a constant contour."""
        samples = [0j, 1 + 3j, 5 + 2j, -2 - 1j]
        self.assertAlmostEqual(sum(diffuse(samples, .01)), sum(samples))
        self.assertEqual(diffuse(samples, 100), [sum(samples) / 4] * 4)
        self.assertEqual(diffuse([5], .1), [5])

    def test_invalid_inputs(self):
        """Reject invalid times and pass length and sample checks to the FFT."""
        with self.assertRaises(TypeError):
            retention(1.5, 0.1)
        with self.assertRaises(ValueError):
            retention(10**400, 0.1)
        for time in (True, 1j, "0"):
            with self.assertRaises(TypeError):
                diffuse([1], time)
        for time in (-1, float("nan"), float("inf"), 10**400):
            with self.assertRaises(ValueError):
                diffuse([1], time)
        for samples in ([], [1, 2, 3], [float("inf")]):
            with self.assertRaises(ValueError):
                diffuse(samples, 0)
