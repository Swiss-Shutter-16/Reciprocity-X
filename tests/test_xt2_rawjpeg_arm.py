"""Tests for the RAW+JPEG arming Fn action (tools/xt2_rawjpeg_arm.py)."""
import unittest

from tools import xt2_rawjpeg_arm as R


class ArmTests(unittest.TestCase):
    def test_default_is_jpeg_fine(self):
        s = R.default_state()
        self.assertEqual(s['image_quality'], 'FINE')
        self.assertFalse(R.is_armed(s))
        self.assertIsNone(R.remaining(s))

    def test_arm_sets_raw_jpeg_and_count(self):
        for n in (1, 3):
            s = R.arm(R.default_state(), n)
            self.assertTrue(R.is_armed(s))
            self.assertEqual(s['image_quality'], 'RAW+FINE')
            self.assertEqual(R.remaining(s), n)

    def test_arm_rejects_bad_count(self):
        for bad in (0, 2, 4, -1):
            with self.assertRaises(R.ArmError):
                R.arm(R.default_state(), bad)

    def test_arm_saves_nondefault_quality(self):
        s0 = R.default_state()
        s0['image_quality'] = 'NORMAL'
        s1 = R.arm(s0, 1)
        self.assertEqual(s1['saved_quality'], 'NORMAL')
        s2 = R.on_capture(s1)   # final armed shot -> restore
        self.assertEqual(s2['image_quality'], 'NORMAL')
        self.assertFalse(R.is_armed(s2))


class CaptureTests(unittest.TestCase):
    def test_counts_down_three_then_restores(self):
        s = R.arm(R.default_state(), 3)
        s = R.on_capture(s)
        self.assertEqual(R.remaining(s), 2)
        s = R.on_capture(s)
        self.assertEqual(R.remaining(s), 1)
        s = R.on_capture(s)              # third successful capture
        self.assertFalse(R.is_armed(s))
        self.assertEqual(s['image_quality'], 'FINE')  # restored
        self.assertIsNone(R.remaining(s))

    def test_failed_capture_does_not_consume(self):
        s = R.arm(R.default_state(), 1)
        s = R.on_capture(s, success=False)
        self.assertTrue(R.is_armed(s))
        self.assertEqual(R.remaining(s), 1)
        s = R.on_capture(s, success=True)
        self.assertFalse(R.is_armed(s))

    def test_capture_when_idle_passes_through(self):
        s0 = R.default_state()
        s1 = R.on_capture(s0)
        self.assertEqual(s1['image_quality'], 'FINE')
        self.assertFalse(R.is_armed(s1))

    def test_single_shot_restores_after_one(self):
        s = R.arm(R.default_state(), 1)
        s = R.on_capture(s)
        self.assertEqual(s['image_quality'], 'FINE')
        self.assertFalse(R.is_armed(s))


class CancelTests(unittest.TestCase):
    def test_cancel_restores_and_is_noop_when_idle(self):
        s = R.arm(R.default_state(), 3)
        s = R.on_capture(s)              # 2 left
        s = R.cancel(s)
        self.assertFalse(R.is_armed(s))
        self.assertEqual(s['image_quality'], 'FINE')
        # cancel again: no-op
        self.assertEqual(R.cancel(s)['image_quality'], 'FINE')

    def test_rearm_keeps_original_saved_quality(self):
        s0 = R.default_state()
        s0['image_quality'] = 'NORMAL'
        s1 = R.arm(s0, 1)                # saved=NORMAL, quality=RAW+FINE
        s2 = R.arm(s1, 3)               # re-arm while armed: saved stays NORMAL
        self.assertEqual(s2['saved_quality'], 'NORMAL')
        self.assertEqual(R.remaining(s2), 3)


class RestoreTests(unittest.TestCase):
    def test_quality_survives_every_cancel_and_rearm_point(self):
        for quality in R.QUALITIES:
            original = dict(R.default_state(), image_quality=quality, recipe='A')
            for initial in R.ALLOWED_COUNTS:
                state = R.arm(original, initial)
                for left in range(initial, 0, -1):
                    with self.subTest(quality=quality, initial=initial, left=left):
                        self.assertEqual(R.remaining(state), left)
                        self.assertEqual(R.cancel(state), original)
                        self.assertEqual(R.on_capture(state, success=False), state)
                        for count in R.ALLOWED_COUNTS:
                            restarted = R.arm(state, count)
                            for _ in range(count):
                                restarted = R.on_capture(restarted)
                            self.assertEqual(restarted, original)
                    state = R.on_capture(state)
                self.assertEqual(state, original)

    def test_incomplete_snapshot_never_guesses_quality(self):
        armed = R.arm(dict(R.default_state(), image_quality='RAW'))
        for field, invalid in [('saved_quality', None), ('saved_quality', 'unknown'),
                               ('remaining', 0), ('remaining', True), ('remaining', 4),
                               ('image_quality', 'NORMAL'), ('armed', 'false'), ('armed', False)]:
            for omit in (False, True):
                state = {**armed, field: invalid}
                if omit:
                    del state[field]
                for operation in (R.arm, R.cancel, R.on_capture, R.status):
                    with self.subTest(state=state, operation=operation):
                        before = state.copy()
                        with self.assertRaises(R.ArmError):
                            operation(state)
                        self.assertEqual(state, before)

    def test_ambiguous_events_and_invalid_initial_quality(self):
        state = R.arm(R.default_state())
        for count in (True, 1.0, 3.0):
            with self.assertRaises(R.ArmError):
                R.arm(state, count)
        for success in ('false', 'true', 0, 1, None):
            with self.assertRaises(R.ArmError):
                R.on_capture(state, success=success)
        with self.assertRaises(R.ArmError):
            R.arm({'image_quality': 'unknown'})


class StatusTests(unittest.TestCase):
    def test_status_text(self):
        self.assertEqual(R.status(R.default_state()), 'FINE')
        self.assertEqual(R.status(R.arm(R.default_state(), 3)), 'RAW+FINE · 3 left')

    def test_no_mutation(self):
        s0 = R.default_state()
        snap = dict(s0)
        R.arm(s0, 3)
        self.assertEqual(s0, snap)


if __name__ == '__main__':
    unittest.main()
