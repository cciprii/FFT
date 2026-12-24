# Polynomial multiplication benchmark

Python 3.13.12 on Linux x86_64. Each input has N integer coefficients drawn from −9 through 9 with seed 31. Each time is the median of five runs after one correctness check per method. Timings include FFT padding and exclude input generation and comparison.

A ratio above 1 means the FFT was faster. The error column shows the largest absolute difference from the exact integer product.

| N | Direct (ms) | FFT (ms) | Direct / FFT | Maximum error |
| ---: | ---: | ---: | ---: | ---: |
| 8 | 0.0028 | 0.0331 | 0.08× | 3.67e-14 |
| 32 | 0.0363 | 0.1625 | 0.22× | 6.70e-14 |
| 128 | 0.6753 | 0.7789 | 0.87× | 2.75e-13 |
| 256 | 2.9054 | 1.7095 | 1.70× | 5.26e-13 |
| 512 | 12.7530 | 4.1960 | 3.04× | 1.07e-12 |
| 513 | 15.2740 | 8.9816 | 1.70× | 8.69e-13 |
| 1024 | 74.9651 | 10.0103 | 7.49× | 1.45e-12 |
| 2048 | 361.9692 | 30.2787 | 11.95× | 3.25e-12 |
| 4096 | 1660.8490 | 59.7122 | 27.81× | 5.55e-12 |
