# Fourier package line coverage

Python 3.13.12 · 23 tests passed · `python3 report.py`

Python’s `trace` module counts executed lines. Branches are not measured.

| Module | Hit | Executable | Coverage | Missed lines |
| --- | ---: | ---: | ---: | --- |
| [fourier.__init__](../fourier/__init__.py) | 0 | 0 | — | — |
| [fourier.polynomial](../fourier/polynomial.py) | 12 | 12 | 100.0% | — |
| [fourier.transform](../fourier/transform.py) | 39 | 39 | 100.0% | — |
| **Total** | **51** | **51** | **100.0%** | |

## Execution counts

Each number before a line is its execution count. A `>>>>>>` marker means the tests missed an executable line. Blank counts indicate non-executable lines.

### fourier.polynomial

```text
    1: """Polynomial multiplication using the radix-2 Fourier transforms."""

    1: from collections.abc import Sequence

    1: from .transform import fft, ifft


    1: def multiply_fft(left: Sequence[complex], right: Sequence[complex]) -> list[complex]:
           """Multiply two polynomials given in ascending order of degree.

           Return m + n - 1 complex coefficients, including any trailing zeros.
           Results are approximate and the inputs are preserved. Each input must
           contain at least one coefficient and satisfy the FFT's numeric checks.
           """
   22:     if len(left) == 0 or len(right) == 0:
    3:         raise ValueError("Each polynomial must have at least one coefficient.")

   19:     length = len(left) + len(right) - 1
           # A shorter transform would wrap higher powers back into the low degrees.
   19:     size = 1 << (length - 1).bit_length()
   19:     a = fft(list(left) + [0] * (size - len(left)))
   16:     b = fft(list(right) + [0] * (size - len(right)))
  407:     product = [x * y for x, y in zip(a, b, strict=True)]
   13:     return ifft(product)[:length]
```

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
   70:     return _transform(samples, inverse=False)


    1: def ifft(spectrum: Sequence[complex]) -> list[complex]:
           """Reconstruct samples from frequency bins using positive angles and 1/N scaling.

           The spectrum is preserved. Its length must be a positive power of two.
           Invalid lengths, non-finite values and overflow raise ValueError.
           Non-numeric bins and booleans raise TypeError.
           """
   41:     return _transform(spectrum, inverse=True)


    1: def _transform(values: Sequence[complex], *, inverse: bool) -> list[complex]:
           """Validate both directions and normalize inverse inputs before summation."""
  111:     size = len(values)
  111:     if size == 0 or size & (size - 1):
    8:         raise ValueError("Provide a positive power-of-two number of samples.")

  103:     signal = []
 2841:     for sample in values:
 2759:         if isinstance(sample, bool) or not isinstance(sample, (int, float, complex)):
    9:             raise TypeError("Each sample must be a real or complex number.")
 2750:         try:
 2750:             value = complex(sample)
    3:         except OverflowError as error:
    3:             raise ValueError("Sample exceeds floating-point range.") from error
 2747:         if not isfinite(value):
    9:             raise ValueError("Samples must be finite.")
               # Scaling first avoids overflow when large bins sum to a finite average.
 2738:         signal.append(value / size if inverse else value)

   82:     result = _radix2(signal, sign=1 if inverse else -1)
   82:     if not all(map(isfinite, result)):
    1:         raise ValueError("The transform overflowed. Reduce the signal amplitude.")
   81:     return result


    1: def _radix2(signal: list[complex], sign: int) -> list[complex]:
           """Combine half-transforms with negative forward or positive inverse angles."""
 5382:     n = len(signal)
 5382:     if n == 1:
 2732:         return signal

 2650:     even = _radix2(signal[::2], sign)
 2650:     odd = _radix2(signal[1::2], sign)
 2650:     bins = [0j] * n
12041:     for k in range(n // 2):
 9391:         rotated = exp(sign * 1j * tau * k / n) * odd[k]
               # The second half of the unit circle reverses the sign of the rotation.
 9391:         bins[k] = even[k] + rotated
 9391:         bins[k + n // 2] = even[k] - rotated
 2650:     return bins
```
