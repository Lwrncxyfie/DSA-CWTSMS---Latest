"""Test for the picture-fitting helper used by the dashboard background (needs Pillow)."""
import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
try:
    from PIL import Image
except ImportError:
    Image = None
from helpers import fit_image_to_size, make_gradient


@unittest.skipIf(Image is None, "Pillow is not installed")
class TestFitImage(unittest.TestCase):
    def test_result_is_exactly_the_requested_size(self):
        for source_size in [(400, 100), (100, 400), (1000, 1000), (3, 3)]:
            picture = Image.new("RGB", source_size, "red")
            self.assertEqual(fit_image_to_size(picture, 1100, 650).size, (1100, 650))

    def test_tiny_or_zero_size_does_not_crash(self):
        self.assertEqual(fit_image_to_size(Image.new("RGB", (50, 50)), 0, 0).size, (1, 1))


@unittest.skipIf(Image is None, "Pillow is not installed")
class TestGradient(unittest.TestCase):
    def test_vertical_gradient_goes_from_first_to_second_colour(self):
        image = make_gradient(10, 100, "#000000", "#ffffff", "vertical")
        self.assertEqual(image.size, (10, 100))
        self.assertEqual(image.getpixel((5, 0)), (0, 0, 0))
        self.assertEqual(image.getpixel((5, 99)), (255, 255, 255))
        self.assertEqual(image.getpixel((0, 50)), image.getpixel((9, 50)))      # same colour across a row

    def test_horizontal_gradient_changes_left_to_right(self):
        image = make_gradient(100, 10, "#ff0000", "#0000ff", "horizontal")
        self.assertEqual(image.getpixel((0, 5)), (255, 0, 0))
        self.assertEqual(image.getpixel((99, 5)), (0, 0, 255))


if __name__ == "__main__":
    unittest.main()
