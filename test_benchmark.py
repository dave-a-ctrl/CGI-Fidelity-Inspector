import unittest

from benchmark import measure


class TranslationTest(unittest.TestCase):
    def test_panel_translations(self):
        rows = list(measure())
        self.assertEqual(len(rows), 6)
        for x, y, dx, dy, error, ssim in rows:
            with self.subTest(x=x, y=y):
                self.assertLess(error, 0.25)
                if x == y == 0:
                    self.assertAlmostEqual(ssim, 1)
                else:
                    self.assertLess(ssim, 1)
