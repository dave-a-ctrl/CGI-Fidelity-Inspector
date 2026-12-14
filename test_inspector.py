import unittest
from pathlib import Path

import cv2
import numpy as np

from inspect_cgi import compare, read


class PanelTests(unittest.TestCase):
    def setUp(self):
        folder = Path(__file__).parent / "examples"
        self.ref = read(str(folder / "reference.png"))
        self.mask = read(str(folder / "mask.png"), cv2.IMREAD_GRAYSCALE)

    def test_control(self):
        result, _ = compare(self.ref, self.ref, self.mask)
        self.assertAlmostEqual(result["ssim"], 1)
        self.assertAlmostEqual(result["median_delta_e00"], 0)

    def test_signed_translation(self):
        for x, y in ((-4, 3), (9, 0), (0, -2)):
            with self.subTest(x=x, y=y):
                shifted = np.roll(self.ref, (y, x), axis=(0, 1))
                result, _ = compare(self.ref, shifted, self.mask)
                self.assertAlmostEqual(result["dx_px"], x, delta=0.6)
                self.assertAlmostEqual(result["dy_px"], y, delta=0.6)

    def test_missing_mask(self):
        with self.assertRaisesRegex(ValueError, "nonempty"):
            compare(self.ref, self.ref, np.zeros_like(self.mask))

    def test_unregistered_frames(self):
        with self.assertRaisesRegex(ValueError, "dimensions"):
            compare(self.ref, self.ref[:-1], self.mask)
