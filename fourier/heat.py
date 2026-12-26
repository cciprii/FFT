"""Spectral solution of the heat equation on a periodic interval of length one."""

from collections.abc import Sequence
from math import exp, isfinite, tau

from .transform import fft, ifft


def retention(frequency: int, time: float) -> float:
    """Return the amplitude fraction left in a Fourier mode at the given time."""
    if type(frequency) is not int:
        raise TypeError("Frequency must be an integer.")
    if isinstance(time, bool) or not isinstance(time, (int, float)):
        raise TypeError("Time must be a real number.")
    try:
        time = float(time)
    except OverflowError as error:
        raise ValueError("Time exceeds floating-point range.") from error
    if not isfinite(time) or time < 0:
        raise ValueError("Time must be finite and nonnegative.")

    if frequency == 0 or time == 0:
        return 1.0
    try:
        return exp(-(tau * frequency) ** 2 * time)
    except OverflowError as error:
        raise ValueError("Frequency exceeds floating-point range.") from error


def diffuse(samples: Sequence[complex], time: float) -> list[complex]:
    """Evolve a periodic signal under u_t = u_xx for a nonnegative time.

    Samples are equally spaced positions on [0, 1). For a complex contour
    the real and imaginary coordinates diffuse independently. The input
    follows the FFT's length and value rules and is never modified.
    """
    bins = fft(samples)
    n = len(bins)
    gains = [retention(k, time) for k in range(n // 2 + 1)]
    for k in range(n):
        # Positive and negative frequencies decay at the same rate.
        bins[k] *= gains[min(k, n - k)]
    return ifft(bins)
