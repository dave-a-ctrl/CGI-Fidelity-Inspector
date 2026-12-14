import unittest

import numpy as np

from review_details import review


class ReviewTests(unittest.TestCase):
    def setUp(self):
        self.frame = np.zeros((64, 128, 3), np.uint8)
        self.frame[16:48, 16:48] = 255
        self.boxes = {"left": [0, 0, 64, 64], "right": [64, 0, 64, 64]}

    def test_identical_and_blank(self):
        left, right = review(self.frame, self.frame, self.boxes)
        for key in ("missing_pct", "added_pct"):
            self.assertEqual(left[key], 0)
            self.assertIsNone(right[key])

    def test_missing_and_new_details(self):
        left, right = review(self.frame, np.roll(self.frame, 64, 1), self.boxes)
        self.assertEqual(left["missing_pct"], 100)
        self.assertEqual(right["added_pct"], 100)
        self.assertIsNone(left["added_pct"])

    def test_tolerance(self):
        shifted = np.roll(self.frame, 1, 0)
        self.assertEqual(review(self.frame, shifted, self.boxes, 1)[0]["missing_pct"], 0)
        self.assertGreater(review(self.frame, shifted, self.boxes, 0)[0]["missing_pct"], 0)

    def test_invalid_inputs(self):
        with self.assertRaises(ValueError):
            review(self.frame, self.frame[:-1], self.boxes)
        for boxes in ({}, {"bad": [-1, 0, 20, 20]}, {"bad": [30, 30, 100, 50]}):
            with self.assertRaises(ValueError):
                review(self.frame, self.frame, boxes)
