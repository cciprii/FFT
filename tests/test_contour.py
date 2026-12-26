"""Trace small PNG fixtures with known geometry and invalid inputs."""

import unittest
from pathlib import Path
from tempfile import TemporaryDirectory

from PIL import Image, ImageDraw

from fourier.contour import load_contour, ridge_outline
from fourier.transform import fft, ifft


class ContourTests(unittest.TestCase):
    """Check that the sampled walk follows the ink without pen-up jumps."""

    def setUp(self):
        """Use a separate temporary PNG for each drawing."""
        folder = TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.path = Path(folder.name) / "stroke.png"
        self.image = Image.new("L", (11, 11), "white")
        self.draw = ImageDraw.Draw(self.image)

    def sample(self, count):
        """Save the current fixture and run the complete PNG reader."""
        self.image.save(self.path)
        return load_contour(self.path, count)

    def test_closed_square(self):
        """Visit every edge once, omitting a duplicated first point."""
        self.draw.rectangle((1, 1, 9, 9), outline=0)
        points = self.sample(32)
        self.assertEqual(len(set(points)), 32)
        for a, b in zip(points, points[1:] + points[:1]):
            self.assertEqual(abs(a - b), 1)
            self.assertIn(1, (a.real, -a.imag, 10 - a.real, 10 + a.imag))

    def test_diagonal_open_stroke(self):
        """Make a return trip along the original line in half-pixel increments."""
        self.draw.line((1, 1, 9, 9), fill=0)
        points = self.sample(32)
        for i, point in enumerate(points):
            expected = (1 + min(i, 32 - i) / 2) * (1 - 1j)
            self.assertAlmostEqual(point, expected)

    def test_tiny_corner(self):
        """Preserve the elbow of a three-pixel path during thinning."""
        self.draw.line([(1, 1), (2, 1), (2, 2)], fill=0)
        self.assertEqual(self.sample(4), [1-1j, 2-1j, 2-2j, 2-1j])

    def test_crossing(self):
        """Visit each arm of a plus sign without cutting across the background."""
        self.draw.line((1, 5, 9, 5), fill=0)
        self.draw.line((5, 1, 5, 9), fill=0)
        points = self.sample(32)
        self.assertEqual(len(set(points)), 17)
        self.assertTrue(all(p.real == 5 or p.imag == -5 for p in points))
        self.assertTrue(all(abs(p - q) == 1 for p, q in zip(points, points[1:] + points[:1])))

    def test_transparency_and_thick_stroke(self):
        """Interpret transparent black as paper and recover the middle of a band."""
        self.image = Image.new("RGBA", (21, 11), (0, 0, 0, 0))
        ImageDraw.Draw(self.image).rectangle((1, 4, 19, 6), fill="black")
        points = self.sample(16)
        self.assertTrue(all(p.imag == -5 for p in points))
        self.assertGreater(max(p.real for p in points) - min(p.real for p in points), 12)

    def test_sample_drawing_round_trip(self):
        """Trace the bundled sketch, transform the samples and recover its geometry."""
        path = Path(__file__).resolve().parents[1] / "examples" / "pulse.png"
        points = load_contour(path)
        self.assertEqual(len(points), 1024)
        self.assertGreater(abs(points[0] - points[512]), 800)
        for actual, expected in zip(ifft(fft(points)), points, strict=True):
            self.assertAlmostEqual(actual, expected, delta=1e-9)

    def test_bad_counts(self):
        """Reject booleans, noninteger counts and unsupported lengths before IO."""
        for count in (True, 4.0, 2, 6, 131072):
            with self.assertRaisesRegex(ValueError, "power of two"):
                load_contour(self.path, count)

    def test_unreadable_or_oversized(self):
        """Report missing, corrupt and oversized images as invalid drawings."""
        with self.assertRaisesRegex(ValueError, "valid PNG"):
            load_contour(self.path)
        self.path.write_bytes(b"bad")
        with self.assertRaisesRegex(ValueError, "valid PNG"):
            load_contour(self.path)
        self.image = Image.new("1", (2001, 2000), 1)
        with self.assertRaisesRegex(ValueError, "four million"):
            self.sample(32)

    def test_blank_solid_and_degenerate(self):
        """Reject blank pages, entirely black pages and dots without a path."""
        with self.assertRaisesRegex(ValueError, "at least two"):
            self.sample(32)
        self.draw.rectangle((3, 3, 4, 4), fill=0)
        with self.assertRaisesRegex(ValueError, "too short"):
            self.sample(32)
        self.draw.rectangle((0, 0, 10, 10), fill=0)
        with self.assertRaisesRegex(ValueError, "on white"):
            self.sample(32)

    def test_disconnected_strokes(self):
        """Reject separate components instead of drawing a connector."""
        self.draw.line((1, 1, 9, 1), fill=0)
        self.draw.line((1, 9, 9, 9), fill=0)
        with self.assertRaisesRegex(ValueError, "connected"):
            self.sample(32)
        self.draw.rectangle((4, 4, 5, 5), fill=0)
        with self.assertRaisesRegex(ValueError, "connected"):
            self.sample(32)

    def test_ridge_mode(self):
        """Recover the known boundary between blue haze and neutral terrain."""
        photo = Image.new("RGB", (9, 10), (40, 100, 180))
        terrain = ImageDraw.Draw(photo)
        heights = [6, 5, 4, 3, 4, 3, 2, 3, 4]
        for x, y in enumerate(heights):
            terrain.line((x, y, x, 9), fill=(60, 65, 50))
        photo.save(self.path)
        outline = ridge_outline(self.path)
        self.assertEqual(sum(outline.histogram()[:128]), len(heights))
        for x, y in enumerate(heights):
            self.assertEqual(outline.getpixel((x, y)), 0)
        points = load_contour(self.path, 16, ridge=True)
        self.assertAlmostEqual(points[0], -6j)
        self.assertAlmostEqual(points[8], 8 - 4j)

    def test_ridge_needs_a_boundary(self):
        """Reject narrow images and columns containing only one region."""
        for size, color in (((1, 8), "blue"), ((8, 8), "blue"), ((8, 8), "white")):
            Image.new("RGB", size, color).save(self.path)
            with self.assertRaises(ValueError):
                load_contour(self.path, ridge=True)
