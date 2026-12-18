"""harvestwright: pixelart-neon-rain local private folder - 2026-12-18 (video frames; written fresh)
pxfind reads videos as well as stills (a 2026-12 wallpaper run skipped every mp4)."""
import contextlib
import io
import json
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

import numpy as np
from PIL import Image

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "skills" / "pixelwright" / "scripts"))
import pxfind  # noqa: E402


def art(seed=3):
    rng = np.random.default_rng(seed)
    pal = rng.integers(0, 255, (12, 3), dtype=np.uint8)
    idx = rng.integers(0, 12, (40, 64))
    idx[:, :32] = idx[:, :1]  # some flat areas, like real art
    return Image.fromarray(pal[idx]).resize((512, 320), Image.NEAREST)


@unittest.skipUnless(shutil.which("ffmpeg") and shutil.which("ffprobe"), "ffmpeg not on PATH")
class VideoScan(unittest.TestCase):
    def setUp(self):
        self.td = Path(tempfile.mkdtemp())
        frames = self.td / "frames"
        frames.mkdir()
        for i in range(24):
            art(i % 2).save(frames / f"{i:03d}.png")
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-framerate", "6", "-i", str(frames / "%03d.png"),
                        "-c:v", "libx264", "-pix_fmt", "yuv420p", str(self.td / "loop.mp4")], check=True)
        shutil.rmtree(frames)
        art().save(self.td / "still.png")

    def tearDown(self):
        shutil.rmtree(self.td, ignore_errors=True)

    def test_video_is_scanned_and_listed(self):
        r = pxfind.score_file(self.td / "loop.mp4")
        self.assertTrue(r["video"])
        self.assertEqual(r["frames"], 4)
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            pxfind.main([str(self.td), "--threshold", "1.01"])
        out = json.loads(buf.getvalue())
        self.assertEqual(out["scanned"], 2)
        self.assertEqual([Path(v["path"]).name for v in out["videos"]], ["loop.mp4"])

    def test_video_study_writes_frames(self):
        info = pxfind.score_file(self.td / "loop.mp4")
        st = pxfind.study(self.td / "loop.mp4", self.td / "study", info)
        self.assertEqual(len(st["native"]), 4)
        self.assertLess(st["native_size"][0], 512)


if __name__ == "__main__":
    unittest.main()
