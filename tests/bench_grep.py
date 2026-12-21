"""memfind vs what an agent does without it, on your own cases (no model calls).

Cases: $MEMFIND_CASES or ~/.config/memfind/cases.json, [{"query": ..., "expect": path}, ...].
Same files as memfind indexes (its roots and excludes). Tokens ~= chars / 4.

Strategies, each scored on tokens read and whether the expected note was reached:
  whole     read the expected note in full (best case for "just open the file")
  grep-read grep -l each query word, rank files by how many words they hold, read whole
            files in that order until the expected one (at most 3): what an agent with
            Grep + Read usually does
  grep-C10  one grep for the query's rarest word with 10 lines of context, every file
  grep-top3 grep every query word with 10 lines of context, in the 3 best-ranked files
  grep-C3   the careful agent: grep the rarest query word with 3 lines of context, files
            ranked by how many query words they hold, first 3 files only
  memfind   memfind <query> (top 3 sections)
"""
import json, math, os, re, subprocess, sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from memfind.config import load_config  # noqa: E402
from memfind.index import walk_markdown  # noqa: E402
from memfind.rank import terms_of  # noqa: E402

CTX = 10


def tok(n_chars):
    return n_chars // 4


def context(lines, hits):
    """grep -n -C CTX output size for these 0-based hit lines (overlaps merged)."""
    keep = set()
    for i in hits:
        keep.update(range(max(0, i - CTX), min(len(lines), i + CTX + 1)))
    return sum(len(lines[i]) + 8 for i in keep) + 4 * max(1, len(hits) // 3)


def main():
    cfg = load_config()
    path = os.path.expanduser(os.environ.get("MEMFIND_CASES") or "~/.config/memfind/cases.json")
    cases = json.load(open(path, encoding="utf-8"))
    files = {}
    for p in walk_markdown(cfg["roots"], set(cfg["exclude_dirs"])):
        with open(p, encoding="utf-8", errors="replace") as f:
            files[p] = f.read().split("\n")
    low = {p: [l.lower() for l in ls] for p, ls in files.items()}
    df = {}

    def docfreq(t):
        if t not in df:
            df[t] = sum(any(t in l for l in ls) for ls in low.values())
        return df[t]

    rows, cols = [], ["whole", "grep-read", "grep-C10", "grep-top3", "grep-C3", "memfind"]
    for c in cases:
        exp, q = os.path.expanduser(c["expect"]), c["query"]
        terms = terms_of(q)
        r = {"q": q}
        r["whole"] = (tok(os.path.getsize(exp)), True)
        # rank files by distinct words held, then total hits
        score = []
        for p, ls in low.items():
            text = "\n".join(ls)
            d = sum(t in text for t in terms)
            if d:
                score.append((-d, -sum(text.count(t) for t in terms), p))
        ranked = [p for *_, p in sorted(score)]
        listing = sum(len(p) + 1 for p in ranked[:20])
        read, hit = listing, False
        for p in ranked[:3]:
            read += sum(len(l) + 1 for l in files[p])
            if p == exp:
                hit = True
                break
        r["grep-read"] = (tok(read), hit)
        present = [t for t in terms if docfreq(t)]
        rare = min(present, key=docfreq) if present else terms[0]
        out, hit = 0, False
        for p, ls in low.items():
            hits = [i for i, l in enumerate(ls) if rare in l]
            if hits:
                out += context(files[p], hits) + len(p) * len(hits)
                hit |= p == exp
        r["grep-C10"] = (tok(out), hit)
        out = 0
        for p in ranked[:3]:
            hits = [i for i, l in enumerate(low[p]) if any(t in l for t in terms)]
            out += context(files[p], hits) + len(p) * len(hits)
        r["grep-top3"] = (tok(out), exp in ranked[:3])
        global CTX
        CTX, out, top = 3, 0, [p for p in ranked if any(rare in l for l in low[p])][:3]
        for p in top:
            hits = [i for i, l in enumerate(low[p]) if rare in l]
            out += context(files[p], hits) + len(p) * len(hits)
        CTX = 10
        r["grep-C3"] = (tok(out), exp in top)
        m = subprocess.run([sys.executable, "-m", "memfind", *q.split()], capture_output=True, text=True,
                           cwd=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))).stdout
        r["memfind"] = (tok(len(m)), exp in m)
        rows.append(r)

    w = 30
    print(f"{'query':{w}}" + "".join(f"{k:>13}" for k in cols))
    for r in rows:
        print(f"{r['q'][:w]:{w}}" + "".join(f"{r[k][0]:>11,}{' ' if r[k][1] else '✗'} " for k in cols))
    print("-" * (w + 13 * len(cols)))
    tot = {k: sum(r[k][0] for r in rows) for k in cols}
    hits = {k: sum(r[k][1] for r in rows) for k in cols}
    print(f"{'total tokens':{w}}" + "".join(f"{tot[k]:>12,} " for k in cols))
    print(f"{'reached the note':{w}}" + "".join(f"{str(hits[k]) + '/' + str(len(rows)):>12} " for k in cols))
    print(f"{'memfind saves vs':{w}}" + "".join(
        f"{'' if k == 'memfind' else str(round(100 * (1 - tot['memfind'] / tot[k]))) + '%':>12} " for k in cols))
    print("\n✗ = the strategy did not reach the expected note.")


if __name__ == "__main__":
    main()
