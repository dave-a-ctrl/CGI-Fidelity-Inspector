import unittest

import numpy as np

from contact_map import grid


class ContactMapTest(unittest.TestCase):
    def test_tile_location_and_sign(self):
        ref = np.zeros((48, 48, 3), np.uint8)
        changed = ref.copy()
        changed[:24, 24:, 1] = 90
        np.testing.assert_array_equal(grid(ref, changed), [[0, 30], [0, 0]])
        np.testing.assert_array_equal(grid(changed, ref), grid(ref, changed))

    def test_incomplete_tiles(self):
        image = np.zeros((25, 24, 3), np.uint8)
        with self.assertRaises(ValueError):
            grid(image, image)
