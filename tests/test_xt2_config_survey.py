"""Tests for tools.xt2_config_survey on synthetic data (no real dump needed)."""

import struct
import unittest

from tools import xt2_config_survey as cs

PAGE = cs.PAGE


class NonzeroRuns(unittest.TestCase):
    def test_runs_coalesce_and_bound(self):
        data = bytearray(PAGE * 6)
        data[PAGE * 1:PAGE * 1 + 3] = b"\x01\x02\x03"   # page 1 hot
        data[PAGE * 2:PAGE * 2 + 1] = b"\x05"            # page 2 hot (adjacent)
        data[PAGE * 4:PAGE * 4 + 1] = b"\x09"            # page 4 hot
        runs = cs.nonzero_page_runs(bytes(data))
        self.assertEqual(runs, [(PAGE * 1, PAGE * 3), (PAGE * 4, PAGE * 5)])


class StrideRecords(unittest.TestCase):
    def test_counts_9_of_12_records(self):
        rec = bytearray(PAGE * 12)
        for p in range(9):
            rec[PAGE * p] = 0xFF          # body non-zero, tail (9..12) zero
        data = bytes(rec) * 4
        offs = cs.stride_records(data, 0, 9, 12)
        self.assertEqual(len(offs), 4)
        self.assertEqual(offs[1], PAGE * 12)

    def test_stops_when_pattern_breaks(self):
        rec = bytearray(PAGE * 12)
        for p in range(9):
            rec[PAGE * p] = 0xFF
        bad = bytearray(PAGE * 12)
        bad[PAGE * 10] = 0xFF             # tail not zero -> pattern breaks
        data = bytes(rec) + bytes(bad) + bytes(rec)
        self.assertEqual(len(cs.stride_records(data, 0, 9, 12)), 1)


class Strings(unittest.TestCase):
    def test_ascii_and_keywords(self):
        data = b"\x00\x01PROVIA\x00\xffxx" + b"\x00" * 10 + b"FUJIFILM\x00"
        self.assertIn("PROVIA", cs.ascii_strings(data))
        hits = cs.keyword_hits(data, ["provia", "nikon"])
        self.assertIn("provia", hits)
        self.assertNotIn("nikon", hits)


class Le16(unittest.TestCase):
    def test_counts_little_endian(self):
        data = struct.pack("<H", 5000) * 3 + b"\x00\x00" + struct.pack("<H", 3200)
        occ = cs.le16_occurrences(data, [5000, 3200, 9999])
        self.assertEqual(occ[5000], 3)
        self.assertEqual(occ[3200], 1)
        self.assertEqual(occ[9999], 0)


class Diff(unittest.TestCase):
    def test_changed_ranges_coalesce(self):
        a = bytearray(PAGE * 5)
        b = bytearray(PAGE * 5)
        b[PAGE * 1] = 1          # page 1 changed
        b[PAGE * 2 + 9] = 2      # page 2 changed (adjacent -> coalesce)
        b[PAGE * 4] = 3          # page 4 changed
        runs = cs.diff(bytes(a), bytes(b))
        self.assertEqual(runs, [(PAGE * 1, PAGE * 2), (PAGE * 4, PAGE)])

    def test_identical_images_no_diff(self):
        a = bytes(PAGE * 3)
        self.assertEqual(cs.diff(a, a), [])

    def test_length_mismatch_reported(self):
        a = bytes(PAGE * 2)
        b = bytes(PAGE * 3)
        runs = cs.diff(a, b)
        self.assertEqual(runs[-1], (PAGE * 2, PAGE))


class Sha(unittest.TestCase):
    def test_sha256_stable(self):
        self.assertEqual(cs.sha256(b"abc"),
                         "ba7816bf8f01cfea414140de5dae2223b00361a396177a9cb410ff61f20015ad")


if __name__ == "__main__":
    unittest.main()
