# Fourier transforms · Assignment 3

This package converts real or complex signals to frequency bins and back using a handwritten radix-2 Cooley–Tukey FFT. It also uses these transforms to multiply polynomials.

## Run the first example

Use Python 3.13 or 3.14. The current version needs only the standard library. If you already have the repository, open a terminal in its root and skip the clone step.

```bash
git clone https://github.com/cciprii/FFT.git
cd FFT
python3 --version
python3 -c 'from fourier.transform import fft; print(fft([3, 3, 3, 3]))'
```

The expected result is `[(12+0j), 0j, 0j, 0j]`. Four samples of value 3 have a sum of 12. All the energy is in the constant component, bin zero.

Try a rotating signal next.

```bash
python3 -c 'from fourier.transform import fft; print([round(abs(z), 8) for z in fft([1, 1j, -1, -1j])])'
```

The magnitudes should be `[0.0, 4.0, 0.0, 0.0]`. The input completes one positive turn in four samples, so bin one holds the signal. Reverse the rotation by swapping `1j` and `-1j` to move the peak to bin three.

## Reconstruct a signal

Run this example from the repository root. It transforms four samples, reconstructs them and reports the largest absolute difference from the original.

```bash
python3 - <<'PY'
from fourier.transform import fft, ifft

samples = [1, 2, 3, 4]
bins = fft(samples)
restored = ifft(bins)
print("Frequency bins", bins)
print("Reconstructed samples", restored)
print("Maximum error", max(abs(a - b) for a, b in zip(samples, restored, strict=True)))
PY
```

The reconstructed samples should be close to 1, 2, 3 and 4, with a maximum error below `1e-12`. Tiny imaginary parts can appear because the rotations use floating-point arithmetic.

To see what the constant component contributes, insert `bins[0] = 0` before the call to `ifft`. Removing the mean of 2.5 shifts the values to approximately `[-1.5, -0.5, 0.5, 1.5]`.

## Multiply polynomials

Give [`multiply_fft(left, right)`](fourier/polynomial.py) the coefficients in ascending order of degree. For example, `[1, 2, 3]` represents 1 + 2x + 3x². Keep zeros for missing powers, so x² is `[0, 0, 1]`.

```bash
python3 - <<'PY'
from fourier.polynomial import multiply_fft

product = multiply_fft([1, 2, 3], [4, 5])
print([round(c.real) for c in product])
PY
```

The output `[4, 13, 22, 15]` represents (1 + 2x + 3x²)(4 + 5x) = 4 + 13x + 22x² + 15x³. The example rounds the real parts for display because these inputs have small integer coefficients. The function returns approximate complex values. Keep both parts when working with complex coefficients. Large integers can lose precision.

Each input must contain at least one finite numeric coefficient. Use `[0]` for the zero polynomial. Empty sequences and non-finite values raise `ValueError`. Booleans and nonnumeric coefficients raise `TypeError`. Input lengths can differ and do not have to be powers of two.

### Why padding matters

For lengths m and n, the highest possible degree is (m − 1) + (n − 1). The result therefore needs m + n − 1 slots, including any trailing zeros. Both inputs are padded with zeros to the smallest power of two P that fits those slots. Without enough space, higher powers wrap into lower ones. For instance, a four-point transform would fold the x⁴ term in (1 + x²)² into the constant term.

Two forward FFTs evaluate the polynomials at the same P roots of unity. Multiplying matching values gives the product at those points. One inverse FFT recovers the coefficients, and the extra padding is discarded. This takes O(P log P) time compared with O(mn) for direct multiplication.

### Compare the two methods

```bash
python3 benchmark.py
```

The script prints a table and checks every coefficient against direct integer multiplication before timing each size. It stops if the maximum absolute error exceeds `1e-8`. The [recorded run](docs/benchmark.md) used the median of five measurements per method. Direct multiplication won at 128 coefficients per input. The FFT first won among the tested sizes at 256, and was about 28 times faster at 4,096. Timings depend on the machine and current load.

Compare the rows for 512 and 513. The product grows from 1,023 to 1,025 coefficients. That pushes the transform size from 1,024 to 2,048, explaining the jump in FFT time.

## Check the implementation

```bash
python3 -m unittest discover -v
python3 report.py
```

The first command lists each test. The second runs the suite under the standard library line tracer and rewrites the [coverage report](docs/coverage.md) only after a successful run. It measures the application package, excluding test code and the reporting script. Run both commands from the repository root. If Python cannot import `fourier`, check that `pwd` ends in `FFT` and that `ls` shows `fourier/` and `tests/`.

Tests check each direction against known results and direct Fourier sums. Round-trip tests exercise both transforms together on real and complex signals. Polynomial tests compare products against hand calculations and direct multiplication, including zero factors and unequal lengths. Other tests check that inputs remain unchanged and invalid values fail clearly.

## API and algorithm

[`fft(samples)`](fourier/transform.py) returns complex coefficients in frequency-bin order. [`ifft(spectrum)`](fourier/transform.py) takes those coefficients in the same order and returns complex samples in their original order. Both return a new list and preserve the input.

Both functions accept a sequence of finite integers, floats or complex numbers. The length must be a positive power of two, including one. The caller chooses whether to pad other lengths, since padding changes the sampled frequency grid.

- A boolean or a nonnumeric sample raises `TypeError`.
- Empty input, unsupported lengths, non-finite samples and floating-point overflow raise `ValueError`.

For a signal of length N, bin k is the sum of `x[j] * exp(-2πi k j / N)` over all sample indices j. The forward transform has no normalization factor. Bin zero is the sum of the samples. Dividing it by N gives the mean.

The inverse reconstructs sample j by summing `(X[k] / N) * exp(+2πi k j / N)` over all bins k. The positive angle reverses the forward rotation. Dividing by N restores the original scale. Applying that division before summation also avoids overflow when large coefficients have a finite average.

Both transforms split the input into even and odd indices until each subsequence has one element. At each level, the algorithm rotates the odd result and adds or subtracts it from the even result. This pair of operations computes outputs k and k + N/2. Each level does linear work across all subsequences, and there are log₂ N levels, giving O(N log N) time in either direction. The direct O(N²) implementations are confined to the tests.
