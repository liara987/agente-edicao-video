# -*- coding: utf-8 -*-
import os
import re
import sys
import tempfile
import unittest

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)),
                                "..", "scripts"))
from captions_common import group_words, write_ass, write_srt  # noqa: E402


def ass_times(path):
    """[(start_cs, end_cs), ...] parsed from Dialogue lines."""
    out = []
    with open(path, encoding="utf-8") as f:
        lines = f.read().splitlines()
    for line in lines:
        if line.startswith("Dialogue:"):
            _, rest = line.split("Dialogue: 0,", 1)
            s, e = rest.split(",", 2)[:2]
            out.append((parse_ass(s), parse_ass(e)))
    return out


def parse_ass(t):
    h, m, rest = t.split(":")
    s, cs = rest.split(".")
    return int(h) * 360000 + int(m) * 6000 + int(s) * 100 + int(cs)


def srt_times(path):
    with open(path, encoding="utf-8") as f:
        txt = f.read()
    out = []
    for s, e in re.findall(r"(\d+:\d+:\d+,\d+) --> (\d+:\d+:\d+,\d+)", txt):
        out.append((parse_srt(s), parse_srt(e)))
    return out


def parse_srt(t):
    h, m, rest = t.split(":")
    s, ms = rest.split(",")
    return (int(h) * 3600000 + int(m) * 60000 + int(s) * 1000 + int(ms)) // 10


def assert_clean(blocks):
    """No overlap, positive duration, ordered."""
    for i, (s, e, _) in enumerate(blocks):
        assert e > s, f"block {i} non-positive: {s}-{e}"
        if i + 1 < len(blocks):
            assert e <= blocks[i + 1][0], \
                f"block {i} ends {e} after next starts {blocks[i + 1][0]}"


class GroupWordsTests(unittest.TestCase):
    def test_fast_speech_no_overlap(self):
        # PT: "Olá" 0.00-0.12, "mundo" 0.16-0.25 — old code ended block 1 at
        # 0.30 > next start 0.16 (overlap).
        words = [{"start": 0.00, "end": 0.12, "word": "Olá"},
                 {"start": 0.16, "end": 0.25, "word": "mundo"}]
        blocks = group_words(words, 1, 1.2, 1.0)
        self.assertEqual(blocks[0], (0, 16, "Olá"))
        self.assertEqual(blocks[1][0], 16)
        assert_clean(blocks)

    def test_segments_out_of_order(self):
        # Segment 1 on the concat timeline comes from LATER in the original.
        words = [{"start": 0.0, "end": 0.5, "word": "body", "seg": 1},
                 {"start": 5.0, "end": 5.5, "word": "hook", "seg": 0}]
        # mapped timeline: seg0 = [0,2), seg1 = [2,5)
        mapped = [{"start": 0.0, "end": 0.5, "word": "hook", "seg": 0},
                  {"start": 2.0, "end": 2.5, "word": "body", "seg": 1}]
        blocks = group_words(mapped, 3, 1.2, 5.0, seg_ends=[2.0, 5.0])
        self.assertEqual(len(blocks), 2)
        self.assertEqual(blocks[0][2], "hook")
        self.assertEqual(blocks[1][2], "body")
        assert_clean(blocks)
        # seg change forces a break even though gap is 1.5s > max_gap anyway
        self.assertLessEqual(blocks[0][1], 200)

    def test_word_straddling_cut_boundary(self):
        # Word starts before, ends after the segment end -> clamped; the block
        # must not cross the segment boundary.
        mapped = [{"start": 1.9, "end": 2.0, "word": "straddle", "seg": 0},
                  {"start": 2.0, "end": 2.4, "word": "next", "seg": 1}]
        blocks = group_words(mapped, 3, 1.2, 3.0, seg_ends=[2.0, 3.0])
        self.assertEqual(blocks[0][2], "straddle")
        self.assertLessEqual(blocks[0][1], 200)
        self.assertGreater(blocks[0][1], blocks[0][0])
        assert_clean(blocks)

    def test_last_block_clamped_to_timeline_end(self):
        words = [{"start": 9.5, "end": 9.9, "word": "end"}]
        blocks = group_words(words, 3, 1.2, 10.0)
        self.assertEqual(blocks[0], (950, 1000, "end"))
        assert_clean(blocks)

    def test_rounding_edge_no_overlap(self):
        # Words 0.004/0.006s apart: after centisecond rounding neither overlap
        # nor zero/negative duration may appear in ASS or SRT.
        words = [{"start": 1.000, "end": 1.004, "word": "a"},
                 {"start": 1.006, "end": 1.2, "word": "b"},
                 {"start": 1.4, "end": 1.404, "word": "c"},
                 {"start": 1.406, "end": 1.7, "word": "d"}]
        blocks = group_words(words, 1, 1.2, 3.0)
        assert_clean(blocks)
        with tempfile.TemporaryDirectory() as d:
            ap, sp = os.path.join(d, "t.ass"), os.path.join(d, "t.srt")
            write_ass(ap, blocks, "1080x1920", "Arial Black", 88, 400)
            write_srt(sp, blocks)
            at, st = ass_times(ap), srt_times(sp)
        self.assertEqual(len(at), len(blocks))
        self.assertEqual(at, st)  # same cs values in both files
        for times in (at, st):
            for i, (s, e) in enumerate(times):
                self.assertGreater(e, s)
                if i + 1 < len(times):
                    self.assertLessEqual(e, times[i + 1][0])

    def test_zero_duration_block_skipped(self):
        # Next word starts so close that even s+1 exceeds the limit -> skip.
        words = [{"start": 0.995, "end": 0.999, "word": "x"},
                 {"start": 0.999, "end": 1.5, "word": "y"}]
        blocks = group_words(words, 1, 1.2, 3.0)
        # s=100 (round(99.5)=100 bankers? python round(99.5)=100), limit=round(99.9)=100
        # either skipped or 1cs that respects the limit
        assert_clean(blocks)
        for s, e, _ in blocks:
            self.assertGreater(e, s)

    def test_max_dur_and_max_words_split(self):
        words = [{"start": i * 0.3, "end": i * 0.3 + 0.25, "word": f"w{i}"}
                 for i in range(10)]
        b2 = group_words(words, 2, 99, 10.0)
        self.assertEqual([t for _, _, t in b2],
                         ["w0 w1", "w2 w3", "w4 w5", "w6 w7", "w8 w9"])
        assert_clean(b2)
        bd = group_words(words, 99, 0.6, 10.0)
        # 0.3 spacing -> 3 words = 0.85s dur > 0.6 -> pairs
        for _, _, t in bd:
            self.assertLessEqual(len(t.split()), 3)
        assert_clean(bd)
        # punctuation break
        wp = [{"start": 0.0, "end": 0.2, "word": "stop."},
              {"start": 0.21, "end": 0.4, "word": "go"}]
        bp = group_words(wp, 99, 99, 5.0)
        self.assertEqual(len(bp), 2)


if __name__ == "__main__":
    unittest.main()
