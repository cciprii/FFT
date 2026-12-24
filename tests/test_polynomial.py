"""Verify linear convolution through the forward and inverse FFTs."""

import unittest
from random import Random

from benchmark import direct_product
from fourier.polynomial import multiply_fft


class PolynomialTests(unittest.TestCase):
    """Compare FFT products with hand calculations and direct multiplication."""

    def assertProductClose(self, left, right, expected):
        """Check the full length and complex error of every coefficient."""
        actual = multiply_fft(left, right)
        self.assertEqual(len(actual), len(expected))
        for degree, (value, target) in enumerate(zip(actual, expected, strict=True)):
            self.assertAlmostEqual(value, target, delta=1e-9, msg=f"degree {degree}")

    def test_known_product(self):
        """Expand (1 + 2x + 3x²)(4 + 5x) independently of both algorithms."""
        left, right = [1, 2, 3], [4, 5]
        expected = [4, 13, 22, 15]
        self.assertEqual(direct_product(left, right), expected)
        self.assertProductClose(left, right, expected)

    def test_constant_and_zero_polynomials(self):
        """Handle a one-point transform, zero factors and explicit trailing zeros."""
        self.assertProductClose([-3], [2], [-6])
        self.assertProductClose([0], [1, 2, 3], [0, 0, 0])
        self.assertProductClose([1, 0], [0, 2, 0], [0, 2, 0, 0])

    def test_highest_degree_does_not_wrap(self):
        """Keep x⁴ out of the constant term when the result needs five slots."""
        self.assertProductClose([1, 0, 1], [1, 0, 1], [1, 0, 2, 0, 1])

    def test_fractional_and_complex_coefficients(self):
        """Preserve imaginary components and fractional values without rounding."""
        self.assertProductClose((0.5, 1j), (2, -1j), [1, 1.5j, 1])

    def test_unequal_lengths_and_input_preservation(self):
        """Compare against exact integer products across padding boundaries."""
        rng = Random(24)
        for m, n in ((1, 9), (3, 5), (7, 2), (6, 4), (32, 33), (65, 90)):
            left = [rng.randint(-10, 10) for _ in range(m)]
            right = [rng.randint(-10, 10) for _ in range(n)]
            originals = (left.copy(), right.copy())
            with self.subTest(m=m, n=n):
                self.assertProductClose(left, right, direct_product(left, right))
                self.assertEqual((left, right), originals)

    def test_empty_polynomials(self):
        """Require a coefficient for each factor, including the zero polynomial."""
        for left, right in (([], []), ([], [1]), ([1], [])):
            with self.assertRaises(ValueError):
                multiply_fft(left, right)

    def test_invalid_coefficients(self):
        """Reject invalid inputs before returning a product."""
        for value in (True, "2", None):
            with self.assertRaises(TypeError):
                multiply_fft([1], [value])
        for value in (float("nan"), 1j * float("inf"), 10**400):
            with self.assertRaises(ValueError):
                multiply_fft([value], [1])

    def test_product_overflow(self):
        """Report overflow even when each individual transform is finite."""
        with self.assertRaises(ValueError):
            multiply_fft([1e308], [2])
