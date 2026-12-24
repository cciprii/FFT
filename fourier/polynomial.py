"""Polynomial multiplication using the radix-2 Fourier transforms."""

from collections.abc import Sequence

from .transform import fft, ifft


def multiply_fft(left: Sequence[complex], right: Sequence[complex]) -> list[complex]:
    """Multiply two polynomials given in ascending order of degree.

    Return m + n - 1 complex coefficients, including any trailing zeros.
    Results are approximate and the inputs are preserved. Each input must
    contain at least one coefficient and satisfy the FFT's numeric checks.
    """
    if len(left) == 0 or len(right) == 0:
        raise ValueError("Each polynomial must have at least one coefficient.")

    length = len(left) + len(right) - 1
    # A shorter transform would wrap higher powers back into the low degrees.
    size = 1 << (length - 1).bit_length()
    a = fft(list(left) + [0] * (size - len(left)))
    b = fft(list(right) + [0] * (size - len(right)))
    product = [x * y for x, y in zip(a, b, strict=True)]
    return ifft(product)[:length]
