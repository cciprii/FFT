# Fourier transforms · Assignment 3

This package computes the discrete Fourier transform of a real or complex signal using a handwritten radix-2 Cooley–Tukey FFT.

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

## Check the implementation

```bash
python3 -m unittest discover -v
python3 report.py
```

The first command lists each test. The second runs the suite under the standard library line tracer and rewrites the [coverage report](docs/coverage.md) only after a successful run. It measures the application package, excluding test code and the reporting script. Run both commands from the repository root. If Python cannot import `fourier`, check that `pwd` ends in `FFT` and that `ls` shows `fourier/` and `tests/`.

Tests compare known signals and deterministic complex samples against the direct DFT formula. They also check that the input remains unchanged and that invalid values fail clearly. Floating-point comparisons use a tolerance because trigonometric calculations introduce rounding errors.

## API and algorithm

[`fft(samples)`](fourier/transform.py) takes a sequence of finite integers, floats or complex numbers. It returns a new list of complex coefficients in frequency-bin order. The length must be a positive power of two, including one. The caller chooses whether to pad other lengths, since padding changes the sampled frequency grid.

- A boolean or a nonnumeric sample raises `TypeError`.
- Empty input, unsupported lengths, non-finite samples and floating-point overflow raise `ValueError`.

For a signal of length N, bin k is the sum of `x[j] * exp(-2πi k j / N)` over all sample indices j. The forward transform has no normalization factor. Bin zero is the sum of the samples. Dividing it by N gives the mean.

The implementation splits the samples into even and odd indices until each subsequence has one element. At each level it rotates the odd result by `exp(-2πi k / N)` and adds or subtracts it from the even result. This pair of operations computes bins k and k + N/2. Each level does linear work across all subsequences, and there are log₂ N levels, giving O(N log N) time. The direct O(N²) implementation is confined to the tests.
