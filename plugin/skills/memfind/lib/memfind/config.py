"""Settings: built-in defaults, overridden by a JSON file.

The file is $MEMFIND_CONFIG, else ~/.config/memfind/config.json. Keys you leave out
keep their default. `memfind --init ~/notes ~/vault` writes one for you.
"""
import json
import os

DEFAULTS = {
    "roots": ["~/notes"],
    "exclude_dirs": [".git", ".obsidian", "node_modules", "__pycache__", ".trash"],
    "split_heading_max_level": 3,
    "gist_chars": 140,
    "default_top": 3,
    "default_max_chars": 1200,
    "cache_file": "~/.cache/memfind/index.json",
    "split_bullets_over_chars": 3000,
}


def config_path():
    return os.path.expanduser(os.environ.get("MEMFIND_CONFIG") or "~/.config/memfind/config.json")


def load_config(path=None):
    path = path or config_path()
    cfg = dict(DEFAULTS)
    if os.path.exists(path):
        with open(path, encoding="utf-8") as f:
            cfg.update(json.load(f))
    cfg["roots"] = [os.path.expanduser(r) for r in cfg["roots"]]
    cfg["cache_file"] = os.path.expanduser(cfg["cache_file"])
    return cfg


def write_config(roots, path=None):
    path = path or config_path()
    os.makedirs(os.path.dirname(path), exist_ok=True)
    cfg = {}
    if os.path.exists(path):
        with open(path, encoding="utf-8") as f:
            cfg = json.load(f)
    cfg["roots"] = roots
    with open(path, "w", encoding="utf-8") as f:
        json.dump(cfg, f, indent=2)
    return path
