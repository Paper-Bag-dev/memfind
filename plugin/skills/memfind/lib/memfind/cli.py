"""CLI wiring only: parse args, call index + rank, print."""
import argparse
import os
import sys

from .config import load_config, write_config
from .index import build_index, read_section
from .rank import search, snippet, header_line


def main(argv=None):
    cfg = load_config()
    ap = argparse.ArgumentParser(prog="memfind", description="Fuzzy section lookup over notes.")
    ap.add_argument("query", nargs="*", help="words to look for")
    ap.add_argument("-n", "--top", type=int, default=cfg["default_top"])
    ap.add_argument("-c", "--max-chars", type=int, default=cfg["default_max_chars"])
    ap.add_argument("-l", "--list", action="store_true", help="paths + headings only, no text")
    ap.add_argument("--open", metavar="PATH#HEADING", help="print one full section")
    ap.add_argument("--stats", action="store_true", help="index size")
    ap.add_argument("--init", nargs="+", metavar="DIR", help="set the folders to index, then exit")
    a = ap.parse_args(argv)
    if a.init:
        print("wrote", write_config(a.init))
        return 0
    index = build_index(cfg)
    if a.stats:
        n = sum(len(e["sections"]) for e in index.values())
        size = sum(e["size"] for e in index.values())
        print(f"{len(index)} files, {n} sections, {size/1e6:.1f} MB")
        return 0
    if a.open:
        path, _, heading = a.open.partition("#")
        path = os.path.expanduser(path)
        for s in index.get(path, {}).get("sections", []):
            if not heading or s["heading"] == heading or s["heading"].endswith(heading):
                print(read_section(path, s))
                return 0
        print("not found", file=sys.stderr)
        return 1
    if not a.query:
        ap.print_help()
        return 2
    hits = search(index, " ".join(a.query), cfg["roots"], a.top)
    if not hits:
        print("no match")
        return 1
    for score, p, s, line in hits:
        print(f"== {p}#{s['heading']}  (lines {s['start']+1}-{s['end']})")
        if not a.list:
            print(snippet(p, s, a.max_chars))
            print()
    return 0
