"""Tests for the 2.39:1 framing guide (tools/xt2_framing_guide.py)."""
import unittest

from tools import xt2_framing_guide as F


class CinemascopeTests(unittest.TestCase):
    def test_239_on_xt2_sensor(self):
        g = F.guide()  # defaults: 6000x4000, 2.39:1
        x, y, w, h = g['crop']
        self.assertEqual((x, w), (0, 6000))          # full width
        self.assertEqual(h, round(6000 / 2.39))      # 2510
        self.assertEqual(y, (4000 - h) // 2)         # centred
        self.assertEqual(g['limited'], 'width')
        # crop aspect ~ 2.39
        self.assertAlmostEqual(w / h, 2.39, places=2)

    def test_two_equal_horizontal_bars(self):
        g = F.guide()
        bars = g['outside']
        self.assertEqual(len(bars), 2)
        top, bottom = bars
        self.assertEqual(top[3], bottom[3])          # equal bar heights (even split)
        # bars + crop exactly tile the frame vertically
        self.assertEqual(top[3] + g['crop'][3] + bottom[3], 4000)

    def test_norm_coords_in_unit_range(self):
        g = F.guide()
        for v in g['crop_norm']:
            self.assertGreaterEqual(v, 0.0)
            self.assertLessEqual(v, 1.0)


class OtherAspectsTests(unittest.TestCase):
    def test_square_is_height_limited(self):
        g = F.guide(6000, 4000, '1:1')
        x, y, w, h = g['crop']
        self.assertEqual((y, h), (0, 4000))          # full height
        self.assertEqual(w, 4000)
        self.assertEqual(g['limited'], 'height')
        self.assertEqual(len(g['outside']), 2)        # left + right pillars

    def test_frame_aspect_equal_has_no_bars(self):
        g = F.guide(6000, 4000, '3:2')
        self.assertEqual(g['crop'], (0, 0, 6000, 4000))
        self.assertEqual(g['outside'], [])

    def test_aspect_parsing_forms_agree(self):
        a = F.guide(6000, 4000, 2.39)['crop']
        b = F.guide(6000, 4000, '2.39:1')['crop']
        c = F.guide(6000, 4000, '239:100')['crop']
        self.assertEqual(a, b)
        self.assertEqual(b, c)

    def test_16_9(self):
        g = F.guide(6000, 4000, '16:9')
        x, y, w, h = g['crop']
        self.assertEqual(w, 6000)
        self.assertEqual(h, round(6000 * 9 / 16))     # 3375
        self.assertEqual(g['limited'], 'width')


class ValidationTests(unittest.TestCase):
    def test_bad_frame_rejected(self):
        for fw, fh in ((0, 100), (100, 0), (-1, 100), (100.0, 100)):
            with self.assertRaises(F.FramingError):
                F.guide(fw, fh, '2.39:1')

    def test_bad_aspect_rejected(self):
        for a in ('0:1', '-2:1', 'abc', 0, -1):
            with self.assertRaises(F.FramingError):
                F.guide(6000, 4000, a)


class HelperTests(unittest.TestCase):
    def test_thirds_inside_crop(self):
        g = F.guide()
        t = F.thirds(g['crop'])
        x, y, w, h = g['crop']
        self.assertEqual(t['vertical'], [x + w // 3, x + 2 * w // 3])
        self.assertEqual(t['horizontal'], [y + h // 3, y + 2 * h // 3])

    def test_describe(self):
        s = F.describe(F.guide())
        self.assertIn('2.39:1', s)
        self.assertIn('6000x2510', s)


if __name__ == '__main__':
    unittest.main()
