"""Forward discrete Fourier transform for power-of-two signal lengths."""

from cmath import exp, isfinite
from collections.abc import Sequence
from math import tau


def fft(samples: Sequence[complex]) -> list[complex]:
    """Return the unscaled DFT in bin order, using negative phase angles.

    The input is preserved. Its length must be a positive power of two.
    Invalid lengths, non-finite values and overflow raise ValueError.
    Non-numeric samples and booleans raise TypeError.
    """
    size = len(samples)
    if size == 0 or size & (size - 1):
        raise ValueError("Provide a positive power-of-two number of samples.")

    signal = []
    for sample in samples:
        if isinstance(sample, bool) or not isinstance(sample, (int, float, complex)):
            raise TypeError("Each sample must be a real or complex number.")
        try:
            value = complex(sample)
        except OverflowError as error:
            raise ValueError("Sample exceeds floating-point range.") from error
        if not isfinite(value):
            raise ValueError("Samples must be finite.")
        signal.append(value)

    spectrum = _radix2(signal)
    if not all(map(isfinite, spectrum)):
        raise ValueError("The transform overflowed. Reduce the signal amplitude.")
    return spectrum


def _radix2(signal: list[complex]) -> list[complex]:
    """Combine the even and odd half-transforms with Cooley–Tukey butterflies."""
    n = len(signal)
    if n == 1:
        return signal

    even = _radix2(signal[::2])
    odd = _radix2(signal[1::2])
    bins = [0j] * n
    for k in range(n // 2):
        rotated = exp(-1j * tau * k / n) * odd[k]
        # The second half of the unit circle reverses the sign of the rotation.
        bins[k] = even[k] + rotated
        bins[k + n // 2] = even[k] - rotated
    return bins
