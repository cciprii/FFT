# Fourier package line coverage

Python 3.13.12 · 9 tests passed · `python3 report.py`

Python’s `trace` module counts executed lines. Branches are not measured.

| Module | Hit | Executable | Coverage | Missed lines |
| --- | ---: | ---: | ---: | --- |
| [fourier.__init__](../fourier/__init__.py) | 0 | 0 | — | — |
| [fourier.transform](../fourier/transform.py) | 35 | 35 | 100.0% | — |
| **Total** | **35** | **35** | **100.0%** | |

## Execution counts

Each number before a line is its execution count. A `>>>>>>` marker means the tests missed an executable line. Blank counts indicate non-executable lines.

### fourier.transform

```text
    1: """Forward discrete Fourier transform for power-of-two signal lengths."""

    1: from cmath import exp, isfinite
    1: from collections.abc import Sequence
    1: from math import tau


    1: def fft(samples: Sequence[complex]) -> list[complex]:
           """Return the unscaled DFT in bin order, using negative phase angles.

           The input is preserved. Its length must be a positive power of two.
           Invalid lengths, non-finite values and overflow raise ValueError.
           Non-numeric samples and booleans raise TypeError.
           """
   23:     size = len(samples)
   23:     if size == 0 or size & (size - 1):
    4:         raise ValueError("Provide a positive power-of-two number of samples.")

   19:     signal = []
  179:     for sample in samples:
  167:         if isinstance(sample, bool) or not isinstance(sample, (int, float, complex)):
    3:             raise TypeError("Each sample must be a real or complex number.")
  164:         try:
  164:             value = complex(sample)
    1:         except OverflowError as error:
    1:             raise ValueError("Sample exceeds floating-point range.") from error
  163:         if not isfinite(value):
    3:             raise ValueError("Samples must be finite.")
  160:         signal.append(value)

   12:     spectrum = _radix2(signal)
   12:     if not all(map(isfinite, spectrum)):
    1:         raise ValueError("The transform overflowed. Reduce the signal amplitude.")
   11:     return spectrum


    1: def _radix2(signal: list[complex]) -> list[complex]:
           """Combine the even and odd half-transforms with Cooley–Tukey butterflies."""
  302:     n = len(signal)
  302:     if n == 1:
  157:         return signal

  145:     even = _radix2(signal[::2])
  145:     odd = _radix2(signal[1::2])
  145:     bins = [0j] * n
  507:     for k in range(n // 2):
  362:         rotated = exp(-1j * tau * k / n) * odd[k]
               # The second half of the unit circle reverses the sign of the rotation.
  362:         bins[k] = even[k] + rotated
  362:         bins[k + n // 2] = even[k] - rotated
  145:     return bins
```
