"""Test both FFT directions against known signals and direct Fourier sums."""

import unittest
from cmath import exp
from math import tau
from random import Random

from fourier.transform import fft, ifft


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


class InverseTransformTests(unittest.TestCase):
    """Check inverse scaling and direction independently and in round trips."""

    def test_single_bin_returns_a_new_list(self):
        """Verify that a single complex coefficient survives normalization."""
        spectrum = [2 - 3j]
        result = ifft(spectrum)
        self.assertEqual(result, spectrum)
        self.assertIsNot(result, spectrum)

    def test_dc_bin_reconstructs_the_mean(self):
        """Check the 1/N factor without computing a forward transform."""
        self.assertEqual(ifft((12, 0, 0, 0)), [3] * 4)

    def test_first_frequency_rotates_counterclockwise(self):
        """Recover one positive turn from a known four-bin spectrum."""
        expected = [1, 1j, -1, -1j]
        for sample, target in zip(ifft([0, 4, 0, 0]), expected, strict=True):
            self.assertAlmostEqual(sample, target, delta=1e-12)

    def test_matches_inverse_definition_and_preserves_input(self):
        """Compare every sample with the direct inverse sum for complex bins."""
        spectrum = [2j, 1, 3 - 4j, -5, 6j, -7j, 8, 1 + 2j]
        original = spectrum.copy()
        n = len(spectrum)
        result = ifft(spectrum)
        self.assertEqual(spectrum, original)
        self.assertEqual(len(result), n)
        for j, sample in enumerate(result):
            expected = sum(z * exp(1j * tau * j * k / n)
                           for k, z in enumerate(original)) / n
            self.assertAlmostEqual(sample, expected, delta=1e-12)

    def test_round_trip_real_and_complex_signals(self):
        """Recover real and complex signals across several recursion depths."""
        rng = Random(23)
        for size in (1, 2, 4, 16, 64, 256):
            real = [rng.uniform(-1, 1) for _ in range(size)]
            mixed = [complex(x, rng.uniform(-1, 1)) for x in real]
            for samples in (real, mixed):
                with self.subTest(size=size, kind=type(samples[0]).__name__):
                    restored = ifft(fft(samples))
                    for actual, target in zip(restored, samples, strict=True):
                        self.assertAlmostEqual(actual, target, delta=1e-12)

    def test_large_bins_are_scaled_before_summation(self):
        """Recover a finite average even when an unscaled sum would overflow."""
        self.assertEqual(ifft([1e308, 1e308]), [1e308, 0])


class ValidationTests(unittest.TestCase):
    """Check that both transforms enforce the same input restrictions."""

    def test_rejects_empty_and_non_power_of_two_lengths(self):
        """Check that unsupported signal lengths raise ValueError."""
        for size in (0, 3, 6, 15):
            for transform in (fft, ifft):
                with self.subTest(size=size, transform=transform), self.assertRaises(ValueError):
                    transform([0] * size)

    def test_rejects_non_numeric_samples_and_booleans(self):
        """Verify that strings, None and booleans raise TypeError."""
        for value in ("3", None, True):
            for transform in (fft, ifft):
                with self.subTest(value=value, transform=transform), self.assertRaises(TypeError):
                    transform([0, value])

    def test_rejects_non_finite_samples(self):
        """Check that NaN and infinite real or imaginary parts raise ValueError."""
        for value in (float("nan"), float("inf"), complex(1, -float("inf"))):
            for transform in (fft, ifft):
                with self.subTest(value=value, transform=transform), self.assertRaises(ValueError):
                    transform([value])

    def test_reports_input_and_output_overflow(self):
        """Check for overflow during sample conversion and FFT arithmetic."""
        for transform in (fft, ifft):
            with self.assertRaises(ValueError):
                transform([10**400])
        with self.assertRaises(ValueError):
            fft([1e308, 1e308])
