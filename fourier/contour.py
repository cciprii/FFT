"""Convert connected black strokes to periodic, evenly spaced complex samples."""

from itertools import pairwise
from operator import attrgetter
from pathlib import Path

from PIL import Image, ImageDraw

# Clockwise neighbors, starting above a pixel. Positive imaginary points up.
_NEIGHBORS = (1j, 1+1j, 1, 1-1j, -1j, -1-1j, -1, -1+1j)


def _read_png(path: str | Path) -> Image.Image:
    """Read one PNG, compositing transparent pixels onto a white background."""
    try:
        with Image.open(path, formats=("PNG",)) as image:
            if image.width * image.height > 4_000_000 or image.is_animated:
                raise ValueError("Use a still PNG of at most four million pixels.")
            rgba = image.convert("RGBA")
            white = Image.new("RGB", image.size, "white")
            white.paste(rgba, mask=rgba.getchannel("A"))
            return white
    except (OSError, Image.DecompressionBombError) as error:
        raise ValueError("Could not read the file. Choose a valid PNG.") from error


def ridge_outline(path: str | Path) -> Image.Image:
    """Find a left-to-right ridge below a blue background and return its stroke.

    Each column votes for the boundary that best separates blue haze above
    from more neutral rock below. This heuristic requires a visible boundary
    throughout the image and is specific to this kind of mountain photograph.
    """
    image = _read_png(path)
    if not 2 <= image.width <= 100_000:
        raise ValueError("A ridge needs 2 to 100,000 image columns.")
    pixels = image.load()
    boundary = []
    for x in range(image.width):
        score = best = 0
        edge = 0
        for y in range(image.height):
            red, _, blue = pixels[x, y]
            # Limit the contribution of any one highlight or shadow.
            score += max(-40, min(40, blue - red - 67))
            if score > best:
                best, edge = score, y + 1
        if edge == 0 or edge == image.height:
            raise ValueError("No clear ridge. Use blue mountains above a darker foreground.")
        boundary.append((x, edge))
    outline = Image.new("L", image.size, "white")
    ImageDraw.Draw(outline).line(boundary, fill="black")
    return outline


def _ink(gray: Image.Image) -> set[complex]:
    """Classify dark pixels and reject empty, solid or excessively dense masks."""
    count = sum(gray.histogram()[:128])
    if count < 2:
        raise ValueError("Draw a connected stroke of at least two dark pixels.")
    if count > 100_000 or count == gray.width * gray.height:
        raise ValueError("Use a stroke on white with at most 100,000 dark pixels.")
    return {complex(i % gray.width, -(i // gray.width))
            for i, level in enumerate(gray.tobytes()) if level < 128}


def _thin(ink: set[complex]) -> set[complex]:
    """Thin thick strokes using the two alternating Zhang–Suen deletion passes."""
    # One-pixel corners can look like removable boundary pixels to the passes.
    if not any(p + 1 in ink and p + 1j in ink and p + 1 + 1j in ink for p in ink):
        return ink
    # A tiny disconnected blob could otherwise vanish during thinning.
    unseen = ink.copy()
    todo = [unseen.pop()]
    while todo:
        p = todo.pop()
        for delta in _NEIGHBORS:
            if p + delta in unseen:
                unseen.remove(p + delta)
                todo.append(p + delta)
    if unseen:
        raise ValueError("Use one connected stroke. Remove isolated marks.")
    while True:
        before = len(ink)
        for first in (True, False):
            remove = set()
            for p in ink:
                ring = [p + delta in ink for delta in _NEIGHBORS]
                if not 2 <= sum(ring) <= 6:
                    continue
                # A single run of neighbors allows removal without splitting a line.
                if sum(a and not b for a, b in pairwise(ring + ring[:1])) != 1:
                    continue
                north, east, south, west = ring[::2]
                if first:
                    protected = east and south and (north or west)
                else:
                    protected = north and west and (east or south)
                if not protected:
                    remove.add(p)
            ink.difference_update(remove)
        if len(ink) == before:
            return ink


def _walk(ink: set[complex]) -> list[complex]:
    """Walk every edge continuously, retracing open ends instead of jumping."""
    if len(ink) < 2:
        raise ValueError("The stroke is too short after thinning.")
    graph = {}
    for p in ink:
        # A diagonal shortcut around a right angle would create a false loop.
        graph[p] = [p + d for d in _NEIGHBORS if p + d in ink and
                    not (d.real and d.imag and
                         (p + d.real in ink or p + d.imag * 1j in ink))]
    odd = [p for p, neighbors in graph.items() if len(neighbors) % 2]
    start = min(odd or ink, key=attrgetter("real", "imag"))
    stack = [start]
    path = []
    # Hierholzer's algorithm. For many branches use both directions of each edge.
    while stack:
        p = stack[-1]
        if graph[p]:
            q = graph[p].pop()
            if len(odd) <= 2:
                graph[q].remove(p)
            stack.append(q)
        else:
            path.append(stack.pop())
    if len(set(path)) != len(ink):
        raise ValueError("Use one connected stroke. Remove isolated marks.")
    path.reverse()  # Backtracking records the end of the walk first.
    if path[0] != path[-1]:
        path.extend(path[-2::-1])
    return path


def _resample(path: list[complex], count: int) -> list[complex]:
    """Interpolate along a closed walk at equal distances, omitting the end copy."""
    length = sum(abs(b - a) for a, b in pairwise(path))
    index = 0
    traveled = 0.0
    points = []
    for i in range(count):
        target = length * i / count
        segment = path[index + 1] - path[index]
        while traveled + abs(segment) < target:
            traveled += abs(segment)
            index += 1
            segment = path[index + 1] - path[index]
        points.append(path[index] + segment * ((target - traveled) / abs(segment)))
    return points


def load_contour(path: str | Path, count: int = 1024, *, ridge: bool = False) -> list[complex]:
    """Trace one PNG stroke as x − iy in pixel units, ready for a periodic FFT.

    Use a power of two from 4 through 65,536. Invalid counts, unreadable
    images and disconnected or degenerate strokes raise ValueError. Select
    ridge mode to extract a mountain boundary from a color photograph first.
    """
    if type(count) is not int or not 4 <= count <= 65536 or count & (count - 1):
        raise ValueError("Use a power of two from 4 to 65,536 samples.")
    gray = ridge_outline(path) if ridge else _read_png(path).convert("L")
    return _resample(_walk(_thin(_ink(gray))), count)
