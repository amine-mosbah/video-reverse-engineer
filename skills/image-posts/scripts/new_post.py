#!/usr/bin/env python3
"""Start a new image post from a template.

  python3 new_post.py <slug> --brand path/to/brand.json [--template phone-post] [--dest posts]

Copies templates/<template>/ to <dest>/<slug>/ and points its post.json at the brand (relative path).
Then edit the HTML and render:
  node <skill>/scripts/shot.mjs <dest>/<slug>/post.json
"""
import argparse
import json
import os
import shutil
import sys

SKILL = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("slug")
    ap.add_argument("--brand", required=True)
    ap.add_argument("--template", default="phone-post")
    ap.add_argument("--dest", default="posts")
    a = ap.parse_args()
    src = os.path.join(SKILL, "templates", a.template)
    if not os.path.isfile(os.path.join(src, "post.json")):
        have = [d for d in os.listdir(os.path.join(SKILL, "templates")) if os.path.isfile(os.path.join(SKILL, "templates", d, "post.json"))]
        sys.exit(f"no post template {a.template}; have: {', '.join(have)}")
    if not os.path.isfile(a.brand):
        sys.exit(f"no brand file at {a.brand}")
    dst = os.path.join(a.dest, a.slug)
    if os.path.exists(dst):
        sys.exit(f"{dst} exists")
    shutil.copytree(src, dst, ignore=shutil.ignore_patterns("out"))
    p = os.path.join(dst, "post.json")
    spec = json.load(open(p))
    spec["brand"] = os.path.relpath(os.path.abspath(a.brand), os.path.abspath(dst))
    json.dump(spec, open(p, "w"), indent=2)
    print(f"created {dst}\nrender: node {os.path.relpath(os.path.join(SKILL, 'scripts', 'shot.mjs'))} {p}")


if __name__ == "__main__":
    main()
