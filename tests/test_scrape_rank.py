"""Smoke tests for the scrape normaliser and the ranking. Run: python3 -m unittest discover tests"""
import csv
import json
import os
import subprocess
import sys
import tempfile
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FX = os.path.join(ROOT, "tests", "fixtures")
NORM = os.path.join(ROOT, "skills", "scrape", "scripts", "normalize.py")
APIFY = os.path.join(ROOT, "skills", "scrape", "scripts", "apify_run.py")
RANK = os.path.join(ROOT, "skills", "rank", "scripts", "build_library.py")


def run(*args, env=None, check=True):
    return subprocess.run([sys.executable, "-I", *args], capture_output=True, text=True, env=env, check=check)


class ScrapeRank(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.mkdtemp()
        self.posts = os.path.join(self.tmp, "posts.jsonl")
        run(NORM, "linkedin", os.path.join(FX, "apify-linkedin-posts.json"), "--source", "competitor page",
            "--followers", os.path.join(FX, "apify-linkedin-companies.json"), "--out", self.posts)
        run(NORM, "csv", os.path.join(FX, "byo.csv"), "--source", "manual", "--out", self.posts, "--append")

    def test_normalise_keeps_full_text(self):
        rows = [json.loads(l) for l in open(self.posts)]
        self.assertEqual(len(rows), 30)
        long = [r for r in rows if len(r["text"]) > 600]
        self.assertTrue(long, "long captions must not be cut")
        self.assertTrue(all("\n" in r["text"] for r in rows), "line breaks must be kept")
        self.assertEqual({r["platform"] for r in rows}, {"linkedin", "other"})
        self.assertTrue(any(r["account_followers"] for r in rows))

    def test_append_dedupes(self):
        run(NORM, "csv", os.path.join(FX, "byo.csv"), "--source", "manual", "--out", self.posts, "--append")
        self.assertEqual(sum(1 for _ in open(self.posts)), 30)

    def test_rank_lift_and_shortlist(self):
        out = os.path.join(self.tmp, "out")
        run(RANK, self.posts, "--out-dir", out, "--now", "2026-12-01")
        with open(os.path.join(out, "library.csv"), newline="") as f:
            rows = list(csv.DictReader(f))
        self.assertEqual(len(rows), 30)
        top = max((r for r in rows if r["lift"]), key=lambda r: float(r["lift"]))
        self.assertGreater(float(top["lift"]), 5)  # the planted outlier
        self.assertTrue(any("\n" in r["text"] and len(r["text"]) > 600 for r in rows))
        self.assertTrue(all(r["lift"] == "" for r in rows if r["is_repost"] == "True"))
        short = json.load(open(os.path.join(out, "shortlist.json")))
        self.assertTrue(short and short[0]["vid"] == "v01")
        self.assertTrue(all(s["media"] in ("video", "short") for s in short))

    def test_apify_without_token_skips_cleanly(self):
        env = {k: v for k, v in os.environ.items() if not k.startswith("APIFY")}
        inp = os.path.join(ROOT, "skills", "scrape", "assets", "apify-inputs", "linkedin-company-posts.json")
        r = run(APIFY, "--actor", "x~y", "--input", inp, "--max-usd", "0.1", "--out", os.path.join(self.tmp, "o.json"),
                env=env, check=False)
        self.assertEqual(r.returncode, 3, r.stderr)
        dry = run(APIFY, "--actor", "x~y", "--input", inp, "--max-usd", "0.1", "--out", "o.json", "--dry-run", env=env)
        self.assertIn("about 300 items", dry.stdout)


if __name__ == "__main__":
    unittest.main()
