# Fourier package line coverage

Python 3.13.12 · 42 tests passed · `python3 report.py`

Python’s `trace` module counts executed lines. Branches are not measured.

| Module | Hit | Executable | Coverage | Missed lines |
| --- | ---: | ---: | ---: | --- |
| [fourier.__init__](../fourier/__init__.py) | 0 | 0 | — | — |
| [fourier.__main__](../fourier/__main__.py) | 18 | 18 | 100.0% | — |
| [fourier.contour](../fourier/contour.py) | 122 | 122 | 100.0% | — |
| [fourier.heat](../fourier/heat.py) | 28 | 28 | 100.0% | — |
| [fourier.polynomial](../fourier/polynomial.py) | 12 | 12 | 100.0% | — |
| [fourier.transform](../fourier/transform.py) | 39 | 39 | 100.0% | — |
| [fourier.view](../fourier/view.py) | 67 | 67 | 100.0% | — |
| **Total** | **286** | **286** | **100.0%** | |

## Execution counts

Each number before a line is its execution count. A `>>>>>>` marker means the tests missed an executable line. Blank counts indicate non-executable lines.

### fourier.__main__

```text
    2: """Launch the contour experiment with a sample drawing or a user PNG."""

    2: from argparse import ArgumentParser
    2: from pathlib import Path

    2: from .contour import load_contour
    2: from .view import show


    2: def main():
           """Load a single drawing and present image problems as command-line errors."""
    2:     parser = ArgumentParser(description=__doc__)
    2:     default = Path(__file__).resolve().parents[1] / "examples" / "ridge.png"
    2:     parser.add_argument("image", nargs="?", type=Path, default=default, help="input PNG")
    2:     parser.add_argument("--ridge", action="store_true", help="trace a ridge below blue mountains")
    2:     args = parser.parse_args()
    2:     try:
    2:         points = load_contour(args.image, ridge=args.ridge)
    1:     except ValueError as error:
    1:         parser.error(str(error))
    1:     show(points)


    2: if __name__ == "__main__":
    2:     main()
```

### fourier.contour

```text
    1: """Convert connected black strokes to periodic, evenly spaced complex samples."""

    1: from itertools import pairwise
    1: from operator import attrgetter
    1: from pathlib import Path

    1: from PIL import Image, ImageDraw

       # Clockwise neighbors, starting above a pixel. Positive imaginary points up.
    1: _NEIGHBORS = (1j, 1+1j, 1, 1-1j, -1j, -1-1j, -1, -1+1j)


    1: def _read_png(path: str | Path) -> Image.Image:
           """Read one PNG, compositing transparent pixels onto a white background."""
   21:     try:
   39:         with Image.open(path, formats=("PNG",)) as image:
   18:             if image.width * image.height > 4_000_000 or image.is_animated:
    1:                 raise ValueError("Use a still PNG of at most four million pixels.")
   17:             rgba = image.convert("RGBA")
   17:             white = Image.new("RGB", image.size, "white")
   17:             white.paste(rgba, mask=rgba.getchannel("A"))
   17:             return white
    4:     except (OSError, Image.DecompressionBombError) as error:
    3:         raise ValueError("Could not read the file. Choose a valid PNG.") from error


    1: def ridge_outline(path: str | Path) -> Image.Image:
           """Find a left-to-right ridge below a blue background and return its stroke.

           Each column votes for the boundary that best separates blue haze above
           from more neutral rock below. This heuristic requires a visible boundary
           throughout the image and is specific to this kind of mountain photograph.
           """
    5:     image = _read_png(path)
    5:     if not 2 <= image.width <= 100_000:
    1:         raise ValueError("A ridge needs 2 to 100,000 image columns.")
    4:     pixels = image.load()
    4:     boundary = []
   22:     for x in range(image.width):
   20:         score = best = 0
   20:         edge = 0
  216:         for y in range(image.height):
  196:             red, _, blue = pixels[x, y]
                   # Limit the contribution of any one highlight or shadow.
  196:             score += max(-40, min(40, blue - red - 67))
  196:             if score > best:
   76:                 best, edge = score, y + 1
   20:         if edge == 0 or edge == image.height:
    2:             raise ValueError("No clear ridge. Use blue mountains above a darker foreground.")
   18:         boundary.append((x, edge))
    2:     outline = Image.new("L", image.size, "white")
    2:     ImageDraw.Draw(outline).line(boundary, fill="black")
    2:     return outline


    1: def _ink(gray: Image.Image) -> set[complex]:
           """Classify dark pixels and reject empty, solid or excessively dense masks."""
   13:     count = sum(gray.histogram()[:128])
   13:     if count < 2:
    1:         raise ValueError("Draw a connected stroke of at least two dark pixels.")
   12:     if count > 100_000 or count == gray.width * gray.height:
    1:         raise ValueError("Use a stroke on white with at most 100,000 dark pixels.")
813114:     return {complex(i % gray.width, -(i // gray.width))
813114:             for i, level in enumerate(gray.tobytes()) if level < 128}


    1: def _thin(ink: set[complex]) -> set[complex]:
           """Thin thick strokes using the two alternating Zhang–Suen deletion passes."""
           # One-pixel corners can look like removable boundary pixels to the passes.
  979:     if not any(p + 1 in ink and p + 1j in ink and p + 1 + 1j in ink for p in ink):
    7:         return ink
           # A tiny disconnected blob could otherwise vanish during thinning.
    4:     unseen = ink.copy()
    4:     todo = [unseen.pop()]
 8131:     while todo:
 8127:         p = todo.pop()
73143:         for delta in _NEIGHBORS:
65016:             if p + delta in unseen:
 8123:                 unseen.remove(p + delta)
 8123:                 todo.append(p + delta)
    4:     if unseen:
    1:         raise ValueError("Use one connected stroke. Remove isolated marks.")
    8:     while True:
    8:         before = len(ink)
   24:         for first in (True, False):
   16:             remove = set()
26759:             for p in ink:
240687:                 ring = [p + delta in ink for delta in _NEIGHBORS]
26743:                 if not 2 <= sum(ring) <= 6:
 9136:                     continue
                       # A single run of neighbors allows removal without splitting a line.
176070:                 if sum(a and not b for a, b in pairwise(ring + ring[:1])) != 1:
 8124:                     continue
 9483:                 north, east, south, west = ring[::2]
 9483:                 if first:
 5591:                     protected = east and south and (north or west)
                       else:
 3892:                     protected = north and west and (east or south)
 9483:                 if not protected:
 6501:                     remove.add(p)
   16:             ink.difference_update(remove)
    8:         if len(ink) == before:
    3:             return ink


    1: def _walk(ink: set[complex]) -> list[complex]:
           """Walk every edge continuously, retracing open ends instead of jumping."""
   10:     if len(ink) < 2:
    1:         raise ValueError("The stroke is too short after thinning.")
    9:     graph = {}
 2559:     for p in ink:
               # A diagonal shortcut around a right angle would create a false loop.
30486:         graph[p] = [p + d for d in _NEIGHBORS if p + d in ink and
 5762:                     not (d.real and d.imag and
 3888:                          (p + d.real in ink or p + d.imag * 1j in ink))]
 2559:     odd = [p for p, neighbors in graph.items() if len(neighbors) % 2]
    9:     start = min(odd or ink, key=attrgetter("real", "imag"))
    9:     stack = [start]
    9:     path = []
           # Hierholzer's algorithm. For many branches use both directions of each edge.
 6820:     while stack:
 6811:         p = stack[-1]
 6811:         if graph[p]:
 3401:             q = graph[p].pop()
 3401:             if len(odd) <= 2:
 1665:                 graph[q].remove(p)
 3401:             stack.append(q)
               else:
 3410:             path.append(stack.pop())
    9:     if len(set(path)) != len(ink):
    1:         raise ValueError("Use one connected stroke. Remove isolated marks.")
    8:     path.reverse()  # Backtracking records the end of the walk first.
    8:     if path[0] != path[-1]:
    5:         path.extend(path[-2::-1])
    8:     return path


    1: def _resample(path: list[complex], count: int) -> list[complex]:
           """Interpolate along a closed walk at equal distances, omitting the end copy."""
 5034:     length = sum(abs(b - a) for a, b in pairwise(path))
    8:     index = 0
    8:     traveled = 0.0
    8:     points = []
 2188:     for i in range(count):
 2180:         target = length * i / count
 2180:         segment = path[index + 1] - path[index]
 7181:         while traveled + abs(segment) < target:
 5001:             traveled += abs(segment)
 5001:             index += 1
 5001:             segment = path[index + 1] - path[index]
 2180:         points.append(path[index] + segment * ((target - traveled) / abs(segment)))
    8:     return points


    1: def load_contour(path: str | Path, count: int = 1024, *, ridge: bool = False) -> list[complex]:
           """Trace one PNG stroke as x − iy in pixel units, ready for a periodic FFT.

           Use a power of two from 4 through 65,536. Invalid counts, unreadable
           images and disconnected or degenerate strokes raise ValueError. Select
           ridge mode to extract a mountain boundary from a color photograph first.
           """
   25:     if type(count) is not int or not 4 <= count <= 65536 or count & (count - 1):
    5:         raise ValueError("Use a power of two from 4 to 65,536 samples.")
   20:     gray = ridge_outline(path) if ridge else _read_png(path).convert("L")
   13:     return _resample(_walk(_thin(_ink(gray))), count)
```

### fourier.heat

```text
    1: """Spectral solution of the heat equation on a periodic interval of length one."""

    1: from collections.abc import Sequence
    1: from math import exp, isfinite, tau

    1: from .transform import fft, ifft


    1: def retention(frequency: int, time: float) -> float:
           """Return the amplitude fraction left in a Fourier mode at the given time."""
  572:     if type(frequency) is not int:
    1:         raise TypeError("Frequency must be an integer.")
  571:     if isinstance(time, bool) or not isinstance(time, (int, float)):
    3:         raise TypeError("Time must be a real number.")
  568:     try:
  568:         time = float(time)
    1:     except OverflowError as error:
    1:         raise ValueError("Time exceeds floating-point range.") from error
  567:     if not isfinite(time) or time < 0:
    3:         raise ValueError("Time must be finite and nonnegative.")

  564:     if frequency == 0 or time == 0:
   18:         return 1.0
  546:     try:
  546:         return exp(-(tau * frequency) ** 2 * time)
    1:     except OverflowError as error:
    1:         raise ValueError("Frequency exceeds floating-point range.") from error


    1: def diffuse(samples: Sequence[complex], time: float) -> list[complex]:
           """Evolve a periodic signal under u_t = u_xx for a nonnegative time.

           Samples are equally spaced positions on [0, 1). For a complex contour
           the real and imaginary coordinates diffuse independently. The input
           follows the FFT's length and value rules and is never modified.
           """
   19:     bins = fft(samples)
   16:     n = len(bins)
  574:     gains = [retention(k, time) for k in range(n // 2 + 1)]
 1094:     for k in range(n):
               # Positive and negative frequencies decay at the same rate.
 1085:         bins[k] *= gains[min(k, n - k)]
    9:     return ifft(bins)
```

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
   90:     return _transform(samples, inverse=False)


    1: def ifft(spectrum: Sequence[complex]) -> list[complex]:
           """Reconstruct samples from frequency bins using positive angles and 1/N scaling.

           The spectrum is preserved. Its length must be a positive power of two.
           Invalid lengths, non-finite values and overflow raise ValueError.
           Non-numeric bins and booleans raise TypeError.
           """
   51:     return _transform(spectrum, inverse=True)


    1: def _transform(values: Sequence[complex], *, inverse: bool) -> list[complex]:
           """Validate both directions and normalize inverse inputs before summation."""
  141:     size = len(values)
  141:     if size == 0 or size & (size - 1):
   10:         raise ValueError("Provide a positive power-of-two number of samples.")

  131:     signal = []
 7094:     for sample in values:
 6985:         if isinstance(sample, bool) or not isinstance(sample, (int, float, complex)):
    9:             raise TypeError("Each sample must be a real or complex number.")
 6976:         try:
 6976:             value = complex(sample)
    3:         except OverflowError as error:
    3:             raise ValueError("Sample exceeds floating-point range.") from error
 6973:         if not isfinite(value):
   10:             raise ValueError("Samples must be finite.")
               # Scaling first avoids overflow when large bins sum to a finite average.
 6963:         signal.append(value / size if inverse else value)

  109:     result = _radix2(signal, sign=1 if inverse else -1)
  109:     if not all(map(isfinite, result)):
    1:         raise ValueError("The transform overflowed. Reduce the signal amplitude.")
  108:     return result


    1: def _radix2(signal: list[complex], sign: int) -> list[complex]:
           """Combine half-transforms with negative forward or positive inverse angles."""
13805:     n = len(signal)
13805:     if n == 1:
 6957:         return signal

 6848:     even = _radix2(signal[::2], sign)
 6848:     odd = _radix2(signal[1::2], sign)
 6848:     bins = [0j] * n
36943:     for k in range(n // 2):
30095:         rotated = exp(sign * 1j * tau * k / n) * odd[k]
               # The second half of the unit circle reverses the sign of the rotation.
30095:         bins[k] = even[k] + rotated
30095:         bins[k + n // 2] = even[k] - rotated
 6848:     return bins
```

### fourier.view

```text
    1: """Desktop comparison of a sampled contour and its heat-smoothed path."""

    1: from matplotlib import pyplot as plt
    1: from matplotlib.widgets import Slider

    1: from .heat import diffuse, retention

    1: PAPER = "#f8f6f0"
    1: INK = "#162e3e"
    1: BLUE = "#28769b"
    1: ORANGE = "#ce491f"
    1: MUTED = "#586c73"
    1: TRACK = "#dce3e1"
    1: MODES = (1, 4, 16)


    1: def _closed_xy(points):
           """Include the first point again only for drawing the last line segment."""
    6:     loop = [*points, points[0]]
 4146:     return [z.real for z in loop], [z.imag for z in loop]


    2: class HeatView:
    1:     """Compare two paths at a fixed scale and inspect Fourier mode decay."""

    1:     def __init__(self, points: list[complex]):
               """Build the plot, reference amplitudes and diffusion-time slider."""
    2:         self.points = points
    2:         self.figure = fig = plt.figure(figsize=(11, 6.6), facecolor=PAPER)
    2:         fig.text(.055, .917, "Heat on a line", size=24, weight="bold", color=INK)
    4:         fig.text(.057, .865, "Watch the sharp turns soften as heat spreads along the stroke.",
    2:                  size=12, color=MUTED)
    4:         fig.text(.945, .923, f"{len(points):,} SAMPLES", ha="right", size=10,
    2:                  color=MUTED, weight="bold")

    2:         ax = fig.add_axes((.055, .36, .89, .45))
    2:         ax.set_axis_off()
    2:         ax.set_aspect("equal")
    2:         ax.plot(*_closed_xy(points), color=BLUE, lw=1.6, label="Original")
    2:         self.curve, = ax.plot([], [], color=ORANGE, lw=2.7, label="After diffusion")
    2:         center = sum(points) / len(points)
    4:         ax.plot(center.real, center.imag, marker="+", ms=12, mew=2, color=INK,
    2:                 linestyle="none", label="Mean position")
    2:         ax.margins(.04)
    4:         fig.legend(loc="center", bbox_to_anchor=(.5, .317), ncols=3, frameon=False,
    2:                    labelcolor=INK, fontsize=11, handlelength=2.6)

    2:         fig.text(.057, .218, "Diffusion time", size=13, color=INK, weight="bold")
    4:         self.slider = Slider(fig.add_axes((.057, .115, .366, .06)), "", 0, .003,
    2:                              valinit=.00020, valfmt="%.5f", valstep=.00001,
    2:                              color=ORANGE, track_color=TRACK, initcolor="none")
    2:         self.slider.valtext.set(color=INK, size=11, family="monospace")
    2:         fig.text(.057, .057, "Drag left to recover the original contour.", color=MUTED, size=10)
    2:         fig.text(.575, .218, "Amplitude remaining", size=13, color=INK, weight="bold")
    2:         meter = fig.add_axes((.575, .044, .37, .152))
    2:         meter.set(xlim=(0, 1), ylim=(-.5, 2.5))
    2:         meter.set_axis_off()
    2:         self.modes = []
    8:         for row, k in enumerate(MODES):
    6:             y = 2 - row
    6:             meter.text(0, y, f"k = {k}", va="center", size=10, color=INK)
    6:             meter.barh(y, .59, height=.28, left=.17, color=TRACK)
    6:             bar, = meter.barh(y, 0, height=.28, left=.17, color=ORANGE)
    6:             label = meter.text(1, y, "", va="center", ha="right", color=INK, size=10)
    6:             self.modes.append((k, bar, label))
    2:         self.slider.on_changed(self.update)
    2:         self.update(self.slider.val)

    1:     def update(self, time: float):
               """Recompute from the original samples so moving backward is reversible."""
    4:         self.curve.set_data(*_closed_xy(diffuse(self.points, time)))
   16:         for k, bar, label in self.modes:
   12:             fraction = retention(k, time)
   12:             bar.set_width(.59 * fraction)
   12:             label.set_text(f"{fraction:.1%}")
    4:         self.figure.canvas.draw_idle()


    1: def show(points: list[complex]):
           """Keep the slider alive while the desktop event loop is running."""
    2:     with plt.rc_context({"toolbar": "None"}):
    1:         view = HeatView(points)
    1:         view.figure.canvas.manager.set_window_title("Fourier Lab")
    1:         plt.show()
```
