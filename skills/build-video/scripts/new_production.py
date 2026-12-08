#!/usr/bin/env python3
"""Start a new production from a template.

  python3 new_production.py <slug> --template music-only|narrated --brand path/to/brand.json \
      [--dest productions] [--title "Title"]

Copies templates/<template>/ to <dest>/<slug>/ and writes production.json with the slug, the title
and the brand path (relative, so the folder can move with its brand). Then:
  python3 <skill>/scripts/run.py <dest>/<slug>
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
    ap.add_argument("--template", default="music-only")
    ap.add_argument("--brand", required=True)
    ap.add_argument("--dest", default="productions")
    ap.add_argument("--title")
    a = ap.parse_args()
    src = os.path.join(SKILL, "templates", a.template)
    if not os.path.isdir(src):
        sys.exit(f"no template {a.template}; have: {', '.join(d for d in os.listdir(os.path.join(SKILL, 'templates')) if os.path.isdir(os.path.join(SKILL, 'templates', d)))}")
    dst = os.path.join(a.dest, a.slug)
    if os.path.exists(dst):
        sys.exit(f"{dst} exists; pick another slug or delete it")
    shutil.copytree(src, dst, ignore=shutil.ignore_patterns("film", "renders", "qa", "audio", "sfx", "node_modules"))
    p = os.path.join(dst, "production.json")
    cfg = json.load(open(p))
    cfg["slug"] = a.slug
    cfg["title"] = a.title or cfg.get("title") or a.slug
    cfg["brand"] = os.path.relpath(os.path.abspath(a.brand), os.path.abspath(dst))
    json.dump(cfg, open(p, "w"), indent=2, ensure_ascii=False)
    open(p, "a").write("\n")
    print(f"created {dst} from the {a.template} template")
    print(f"next: edit {dst}/cues.py (beats and words), template.html (scenes), music/arrangement.js (score)")
    print(f"then: python3 {os.path.relpath(os.path.join(SKILL, 'scripts', 'run.py'))} {dst}")


if __name__ == "__main__":
    main()
