"""Strata's music: ours in every slot, in harmony, and within what the engine can play."""

import glob
import os
import re
import sys
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
sys.path.insert(0, os.path.join(ROOT, "tools/strata"))

import gen_music  # noqa: E402
from music.songs import SONGS  # noqa: E402


class MusicTest(unittest.TestCase):
    def test_no_stock_song(self):
        with open(os.path.join(ROOT, "sound/song_table.inc")) as f:
            songs = set(re.findall(r"song (mus_\w+)", f.read()))
        self.assertEqual({s for s in songs if not s.startswith("mus_strata_")}, set())
        files = glob.glob(os.path.join(ROOT, "sound/songs/midi/mus_*.mid"))
        self.assertEqual({os.path.basename(f)[:-4] for f in files}, songs)

    def test_melodies_fit_their_chords(self):
        self.assertEqual([p for s in SONGS for p in s.problems()], [])

    def test_maps_use_strata_names(self):
        for path in glob.glob(os.path.join(ROOT, "data/maps/Strata*/map.json")):
            with open(path) as f:
                self.assertIn('"music": "MUS_STRATA_', f.read(), path)

    def test_jingles_fit_the_wait(self):
        """The game waits a fixed time for a jingle (sFanfares): long enough, without a gap after."""
        length = {s.name: s.seconds * 60 for s in SONGS}
        with open(os.path.join(ROOT, "src/sound.c")) as f:
            rows = re.findall(r"\{ MUS_(\w+),\s*(\d+) \}", f.read())
        self.assertGreater(len(rows), 10)
        for const, frames in rows:
            need = length[gen_music.song_for(const)]
            self.assertTrue(need <= int(frames) <= need + 30, (const, need, frames))


if __name__ == "__main__":
    unittest.main()
