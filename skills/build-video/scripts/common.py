"""Shared helpers for the build-video scripts (production and brand loading)."""
import json
import os

SKILL = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def load_production(prod):
    prod = os.path.abspath(prod)
    cfg = json.load(open(os.path.join(prod, "production.json")))
    brand_path = os.path.normpath(os.path.join(prod, cfg["brand"]))
    brand = json.load(open(brand_path))
    return prod, cfg, brand, os.path.dirname(brand_path)


def read_key(*envs):
    """Return a key from the first env var set: NAME_FILE (a path) or NAME (the value). Never printed."""
    for name in envs:
        if name.endswith("_FILE") and os.environ.get(name):
            with open(os.path.expanduser(os.environ[name])) as f:
                return f.read().strip()
        if not name.endswith("_FILE") and os.environ.get(name):
            return os.environ[name].strip()
    return None
