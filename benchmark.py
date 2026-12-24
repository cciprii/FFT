"""Compare direct and FFT polynomial products on reproducible integer inputs."""

from functools import partial
from platform import machine, python_version, system
from random import Random
from statistics import median
from timeit import repeat

from fourier.polynomial import multiply_fft


def direct_product(left, right):
    """Compute a reference product by distributing each term over the other input."""
    result = [0] * (len(left) + len(right) - 1)
    for i, a in enumerate(left):
        for j, b in enumerate(right):
            result[i + j] += a * b
    return result


def median_ms(method, left, right):
    """Return the median duration of five individual products in milliseconds."""
    timings = repeat(partial(method, left, right), number=1, repeat=5)
    return 1000 * median(timings)


def main():
    """Check each coefficient before timing both algorithms on the same inputs."""
    rng = Random(31)
    print("# Polynomial multiplication benchmark\n")
    print(f"Python {python_version()} on {system()} {machine()}. "
          "Each input has N integer coefficients drawn from −9 through 9 with seed 31. "
          "Each time is the median of five runs after one correctness check per method. "
          "Timings include FFT padding and exclude input generation and comparison.\n")
    print("A ratio above 1 means the FFT was faster. "
          "The error column shows the largest absolute difference from the exact integer product.\n")
    print("| N | Direct (ms) | FFT (ms) | Direct / FFT | Maximum error |")
    print("| ---: | ---: | ---: | ---: | ---: |")
    for size in (8, 32, 128, 256, 512, 513, 1024, 2048, 4096):
        left = [rng.randint(-9, 9) for _ in range(size)]
        right = [rng.randint(-9, 9) for _ in range(size)]
        expected = direct_product(left, right)
        actual = multiply_fft(left, right)
        error = max(abs(x - y) for x, y in zip(actual, expected, strict=True))
        if error > 1e-8:
            raise ArithmeticError(f"Product mismatch at N={size}, maximum error {error}")
        direct = median_ms(direct_product, left, right)
        fast = median_ms(multiply_fft, left, right)
        print(f"| {size} | {direct:.4f} | {fast:.4f} | {direct / fast:.2f}× | {error:.2e} |")


if __name__ == "__main__":
    main()
