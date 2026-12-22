"""Test the FFT against known signals and a direct evaluation of the DFT."""

import unittest
from cmath import exp
from math import tau
from random import Random

from fourier.transform import fft


def direct_dft(samples):
    """Evaluate every frequency independently in quadratic time for small tests."""
    n = len(samples)
    return [
        sum(x * exp(-1j * tau * k * j / n) for j, x in enumerate(samples))
        for k in range(n)
    ]


class TransformTests(unittest.TestCase):
    """Verify FFT results, input preservation and error handling."""

    def test_single_sample_returns_a_new_list(self):
        """Check that the base case returns a separate copy of the input."""
        samples = [4 - 2j]
        result = fft(samples)
        self.assertEqual(result, samples)
        self.assertIsNot(result, samples)

    def test_constant_signal_has_only_a_dc_component(self):
        """Verify that bin zero holds the sum and all other bins vanish."""
        self.assertEqual(fft([3] * 8), [24] + [0] * 7)

    def test_impulse_has_a_flat_spectrum(self):
        """Check that a unit impulse at index zero produces one in every bin."""
        self.assertEqual(fft((1, 0, 0, 0)), [1] * 4)

    def test_positive_and_negative_rotations_land_in_opposite_bins(self):
        """Verify the phase convention using one turn in each direction."""
        for direction in (1, -1):
            signal = [exp(direction * 1j * tau * j / 8) for j in range(8)]
            expected = [0j] * 8
            expected[direction] = 8
            for actual, target in zip(fft(signal), expected, strict=True):
                self.assertAlmostEqual(actual, target, delta=1e-12)

    def test_matches_definition_and_preserves_input(self):
        """Compare complex signals against the direct DFT and check for mutation."""
        rng = Random(31)
        for size in (2, 4, 8, 16, 32, 64):
            samples = [complex(rng.uniform(-1, 1), rng.uniform(-1, 1)) for _ in range(size)]
            original = samples.copy()
            with self.subTest(size=size):
                expected = direct_dft(original)
                for actual, target in zip(fft(samples), expected, strict=True):
                    self.assertAlmostEqual(actual, target, delta=1e-10)
                self.assertEqual(samples, original)

    def test_rejects_empty_and_non_power_of_two_lengths(self):
        """Check that unsupported signal lengths raise ValueError."""
        for size in (0, 3, 6, 15):
            with self.subTest(size=size), self.assertRaises(ValueError):
                fft([0] * size)

    def test_rejects_non_numeric_samples_and_booleans(self):
        """Verify that strings, None and booleans raise TypeError."""
        for value in ("3", None, True):
            with self.subTest(value=value), self.assertRaises(TypeError):
                fft([0, value])

    def test_rejects_non_finite_samples(self):
        """Check that NaN and infinite real or imaginary parts raise ValueError."""
        for value in (float("nan"), float("inf"), complex(1, -float("inf"))):
            with self.subTest(value=value), self.assertRaises(ValueError):
                fft([value])

    def test_reports_input_and_output_overflow(self):
        """Check for overflow during sample conversion and FFT arithmetic."""
        for samples in ([10**400], [1e308, 1e308]):
            with self.assertRaises(ValueError):
                fft(samples)
