"""Forward and inverse Fourier transforms for power-of-two signal lengths."""

from cmath import exp, isfinite
from collections.abc import Sequence
from math import tau


def fft(samples: Sequence[complex]) -> list[complex]:
    """Return the unscaled DFT in bin order, using negative phase angles.

    The input is preserved. Its length must be a positive power of two.
    Invalid lengths, non-finite values and overflow raise ValueError.
    Non-numeric samples and booleans raise TypeError.
    """
    return _transform(samples, inverse=False)


def ifft(spectrum: Sequence[complex]) -> list[complex]:
    """Reconstruct samples from frequency bins using positive angles and 1/N scaling.

    The spectrum is preserved. Its length must be a positive power of two.
    Invalid lengths, non-finite values and overflow raise ValueError.
    Non-numeric bins and booleans raise TypeError.
    """
    return _transform(spectrum, inverse=True)


def _transform(values: Sequence[complex], *, inverse: bool) -> list[complex]:
    """Validate both directions and normalize inverse inputs before summation."""
    size = len(values)
    if size == 0 or size & (size - 1):
        raise ValueError("Provide a positive power-of-two number of samples.")

    signal = []
    for sample in values:
        if isinstance(sample, bool) or not isinstance(sample, (int, float, complex)):
            raise TypeError("Each sample must be a real or complex number.")
        try:
            value = complex(sample)
        except OverflowError as error:
            raise ValueError("Sample exceeds floating-point range.") from error
        if not isfinite(value):
            raise ValueError("Samples must be finite.")
        # Scaling first avoids overflow when large bins sum to a finite average.
        signal.append(value / size if inverse else value)

    result = _radix2(signal, sign=1 if inverse else -1)
    if not all(map(isfinite, result)):
        raise ValueError("The transform overflowed. Reduce the signal amplitude.")
    return result


def _radix2(signal: list[complex], sign: int) -> list[complex]:
    """Combine half-transforms with negative forward or positive inverse angles."""
    n = len(signal)
    if n == 1:
        return signal

    even = _radix2(signal[::2], sign)
    odd = _radix2(signal[1::2], sign)
    bins = [0j] * n
    for k in range(n // 2):
        rotated = exp(sign * 1j * tau * k / n) * odd[k]
        # The second half of the unit circle reverses the sign of the rotation.
        bins[k] = even[k] + rotated
        bins[k + n // 2] = even[k] - rotated
    return bins
