"""Smoke tests for new_production, cues, build, qa, showcase and new_post. No network, no keys.

Run: python3 -m unittest discover tests
Tests that need ffmpeg or the skills' node_modules skip when those are missing.
"""
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BV = os.path.join(ROOT, "skills", "build-video", "scripts")
QA = os.path.join(ROOT, "skills", "qa", "scripts", "qa.py")
SHOW = os.path.join(ROOT, "skills", "showcase", "scripts", "build_showcase.py")
POST = os.path.join(ROOT, "skills", "image-posts", "scripts", "new_post.py")
BRAND = os.path.join(ROOT, "brands", "acme", "brand.json")
HAS_FFMPEG = shutil.which("ffmpeg") and shutil.which("ffprobe")
HAS_NODE_MODULES = os.path.isdir(os.path.join(ROOT, "skills", "build-video", "node_modules", "three"))


def run(*args, check=True, cwd=None):
    return subprocess.run([sys.executable, "-I", *args], capture_output=True, text=True, check=check, cwd=cwd)


def ffmpeg(*args):
    subprocess.run(["ffmpeg", "-v", "error", "-y", *args], check=True)


class Production(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.mkdtemp()

    def tearDown(self):
        shutil.rmtree(self.tmp, ignore_errors=True)

    def new(self, template):
        run(os.path.join(BV, "new_production.py"), "t1", "--template", template, "--brand", BRAND,
            "--dest", self.tmp, "--title", "Test film")
        return os.path.join(self.tmp, "t1")

    def test_new_production_points_at_brand(self):
        prod = self.new("music-only")
        cfg = json.load(open(os.path.join(prod, "production.json")))
        self.assertEqual(cfg["slug"], "t1")
        self.assertEqual(cfg["title"], "Test film")
        self.assertEqual(os.path.normpath(os.path.join(prod, cfg["brand"])), os.path.normpath(BRAND))

    def test_music_only_cues(self):
        prod = self.new("music-only")
        run(os.path.join(prod, "cues.py"), cwd=prod)
        c = json.load(open(os.path.join(prod, "cues.json")))["cues"]
        self.assertAlmostEqual(c["duration"], 16.75)
        times = [c[k] for k in ("open", "turn", "plan", "approve", "end")]
        self.assertEqual(times, sorted(times), "scenes must run in order")
        self.assertLess(c["endUrlT"], c["duration"])

    def test_narrated_cues_with_placeholder_voice(self):
        prod = self.new("narrated")
        r = run(os.path.join(BV, "voice.py"), prod, "--placeholder")
        self.assertIn("placeholder", r.stdout)
        run(os.path.join(prod, "cues.py"), cwd=prod)
        d = json.load(open(os.path.join(prod, "cues.json")))
        starts = [v["t"] for v in d["voice"]]
        self.assertEqual(starts, sorted(starts))
        self.assertGreater(d["cues"]["duration"], starts[-1])

    @unittest.skipUnless(HAS_NODE_MODULES, "run npm ci in skills/build-video")
    def test_build_fills_every_placeholder(self):
        prod = self.new("music-only")
        run(os.path.join(prod, "cues.py"), cwd=prod)
        run(os.path.join(BV, "build.py"), prod)
        html = open(os.path.join(prod, "film", "index.html")).read()
        self.assertIsNone(re.search(r"__[A-Z][A-Z0-9_]*__", html))
        for f in ("js/gsap.min.js", "js/three.min.js", "fonts/Geist.ttf", "brand/logo3d.svg"):
            self.assertTrue(os.path.exists(os.path.join(prod, "film", "assets", f)), f)
        self.assertIn("--accent: #FF5B2E", html)

    def test_build_fails_on_unknown_placeholder(self):
        if not HAS_NODE_MODULES:
            self.skipTest("run npm ci in skills/build-video")
        prod = self.new("music-only")
        run(os.path.join(prod, "cues.py"), cwd=prod)
        with open(os.path.join(prod, "template.html"), "a") as f:
            f.write("<!-- __NOT_A_CUE__ -->")
        r = run(os.path.join(BV, "build.py"), prod, check=False)
        self.assertNotEqual(r.returncode, 0)


@unittest.skipUnless(HAS_FFMPEG, "needs ffmpeg")
class QaGates(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.mkdtemp()

    def tearDown(self):
        shutil.rmtree(self.tmp, ignore_errors=True)

    def make(self, name, black_gap):
        out = os.path.join(self.tmp, name)
        parts = ["testsrc2=size=1080x1350:rate=30:duration=2"]
        vf = "[0][1]concat=n=2:v=1[v]"
        inputs = ["-f", "lavfi", "-i", parts[0]]
        if black_gap:
            inputs += ["-f", "lavfi", "-i", "color=c=0xF6F4EF:size=1080x1350:rate=30:duration=1"]
        else:
            inputs += ["-f", "lavfi", "-i", "testsrc2=size=1080x1350:rate=30:duration=1"]
        inputs += ["-f", "lavfi", "-i", "sine=frequency=330:sample_rate=48000:duration=3"]
        ffmpeg(*inputs, "-filter_complex", vf + ";[2]volume=0.25[a]", "-map", "[v]", "-map", "[a]",
               "-c:v", "libx264", "-pix_fmt", "yuv420p", "-c:a", "aac", "-shortest", out)
        return out

    def gates(self, video):
        r = run(QA, video, "--out", os.path.join(self.tmp, "qa-" + os.path.basename(video)), check=False)
        rows = {}
        for line in r.stdout.splitlines():
            m = re.match(r"(PASS|FAIL|LOOK|SKIP)\s+(\S+)", line)
            if m:
                rows[m.group(2)] = m.group(1)
        return r.returncode, rows

    def test_flat_stretch_is_caught(self):
        code, rows = self.gates(self.make("gap.mp4", True))
        self.assertEqual(rows.get("flat"), "FAIL")
        self.assertEqual(code, 1)

    def test_busy_video_has_no_flat_stretch(self):
        _, rows = self.gates(self.make("busy.mp4", False))
        self.assertEqual(rows.get("flat"), "PASS")
        self.assertEqual(rows.get("container"), "PASS")


class Showcase(unittest.TestCase):
    @unittest.skipUnless(HAS_FFMPEG, "needs ffmpeg")
    def test_showcase_copies_media_and_marks_missing(self):
        tmp = tempfile.mkdtemp()
        try:
            ffmpeg("-f", "lavfi", "-i", "color=c=red:size=108x135", "-frames:v", "1", os.path.join(tmp, "a.png"))
            man = {"title": "Test pack", "brand": os.path.relpath(BRAND, tmp),
                   "items": [{"type": "image", "title": "Red", "file": "a.png", "caption": "Hello </script>"},
                             {"type": "video", "title": "Gone", "file": "nope.mp4"}]}
            json.dump(man, open(os.path.join(tmp, "manifest.json"), "w"))
            run(SHOW, os.path.join(tmp, "manifest.json"), "--zip")
            html = open(os.path.join(tmp, "site", "index.html")).read()
            self.assertIn("Not rendered yet", html)
            self.assertNotIn("Hello </script>", html)  # caption JSON cannot close the script tag
            self.assertTrue(os.path.exists(os.path.join(tmp, "site", "media", "red.png")))
            self.assertTrue(os.path.exists(os.path.join(tmp, "site.zip")))
            self.assertNotRegex(html, r"https?://(?!www\.w3\.org)")  # nothing loads from the internet
            r = run(SHOW, os.path.join(tmp, "manifest.json"), "--strict", check=False)
            self.assertNotEqual(r.returncode, 0)
        finally:
            shutil.rmtree(tmp, ignore_errors=True)


class NewPost(unittest.TestCase):
    def test_new_post_points_at_brand(self):
        tmp = tempfile.mkdtemp()
        try:
            run(POST, "p1", "--brand", BRAND, "--dest", tmp)
            spec = json.load(open(os.path.join(tmp, "p1", "post.json")))
            self.assertEqual(os.path.normpath(os.path.join(tmp, "p1", spec["brand"])), os.path.normpath(BRAND))
            self.assertTrue(os.path.exists(os.path.join(tmp, "p1", "post.html")))
        finally:
            shutil.rmtree(tmp, ignore_errors=True)


if __name__ == "__main__":
    unittest.main()
