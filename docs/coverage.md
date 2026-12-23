# Fourier package line coverage

Python 3.13.12 · 15 tests passed · `python3 report.py`

Python’s `trace` module counts executed lines. Branches are not measured.

| Module | Hit | Executable | Coverage | Missed lines |
| --- | ---: | ---: | ---: | --- |
| [fourier.__init__](../fourier/__init__.py) | 0 | 0 | — | — |
| [fourier.transform](../fourier/transform.py) | 39 | 39 | 100.0% | — |
| **Total** | **39** | **39** | **100.0%** | |

## Execution counts

Each number before a line is its execution count. A `>>>>>>` marker means the tests missed an executable line. Blank counts indicate non-executable lines.

### fourier.transform

```text
    1: """Forward and inverse Fourier transforms for power-of-two signal lengths."""

    1: from cmath import exp, isfinite
    1: from collections.abc import Sequence
    1: from math import tau


    1: def fft(samples: Sequence[complex]) -> list[complex]:
           """Return the unscaled DFT in bin order, using negative phase angles.

           The input is preserved. Its length must be a positive power of two.
           Invalid lengths, non-finite values and overflow raise ValueError.
           Non-numeric samples and booleans raise TypeError.
           """
   35:     return _transform(samples, inverse=False)


    1: def ifft(spectrum: Sequence[complex]) -> list[complex]:
           """Reconstruct samples from frequency bins using positive angles and 1/N scaling.

           The spectrum is preserved. Its length must be a positive power of two.
           Invalid lengths, non-finite values and overflow raise ValueError.
           Non-numeric bins and booleans raise TypeError.
           """
   28:     return _transform(spectrum, inverse=True)


    1: def _transform(values: Sequence[complex], *, inverse: bool) -> list[complex]:
           """Validate both directions and normalize inverse inputs before summation."""
   63:     size = len(values)
   63:     if size == 0 or size & (size - 1):
    8:         raise ValueError("Provide a positive power-of-two number of samples.")

   55:     signal = []
 1609:     for sample in values:
 1568:         if isinstance(sample, bool) or not isinstance(sample, (int, float, complex)):
    6:             raise TypeError("Each sample must be a real or complex number.")
 1562:         try:
 1562:             value = complex(sample)
    2:         except OverflowError as error:
    2:             raise ValueError("Sample exceeds floating-point range.") from error
 1560:         if not isfinite(value):
    6:             raise ValueError("Samples must be finite.")
               # Scaling first avoids overflow when large bins sum to a finite average.
 1554:         signal.append(value / size if inverse else value)

   41:     result = _radix2(signal, sign=1 if inverse else -1)
   41:     if not all(map(isfinite, result)):
    1:         raise ValueError("The transform overflowed. Reduce the signal amplitude.")
   40:     return result


    1: def _radix2(signal: list[complex], sign: int) -> list[complex]:
           """Combine half-transforms with negative forward or positive inverse angles."""
 3055:     n = len(signal)
 3055:     if n == 1:
 1548:         return signal

 1507:     even = _radix2(signal[::2], sign)
 1507:     odd = _radix2(signal[1::2], sign)
 1507:     bins = [0j] * n
 6902:     for k in range(n // 2):
 5395:         rotated = exp(sign * 1j * tau * k / n) * odd[k]
               # The second half of the unit circle reverses the sign of the rotation.
 5395:         bins[k] = even[k] + rotated
 5395:         bins[k + n // 2] = even[k] - rotated
 1507:     return bins
```
