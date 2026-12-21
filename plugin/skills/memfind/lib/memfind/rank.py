"""Ranks sections for a query: fzf fuzzy match on 'path › heading › gist' plus exact-term hits in the body.

fzf gives typo-tolerant matching on names; body hits catch facts buried under a vague heading.
Both are deterministic; no model calls.
"""
import os
import re
import shutil
import subprocess

from .index import read_section


def header_line(path, section, roots):
    rel = path
    for r in roots:
        if path.startswith(r + os.sep):
            rel = os.path.basename(r) + "/" + os.path.relpath(path, r)
            break
    return f"{rel} › {section['heading']} › {section['gist']}"


def fzf_ranks(query, lines):
    """Return {line_no: rank} for lines fzf matches (rank 0 = best). Empty if fzf is missing."""
    fzf = shutil.which("fzf")
    if not fzf or not lines:
        return {}
    numbered = "\n".join(f"{i}\t{l}" for i, l in enumerate(lines))
    res = subprocess.run([fzf, "--filter", query, "--delimiter", "\t", "--nth", "2.."],
                         input=numbered, capture_output=True, text=True)
    return {int(l.split("\t", 1)[0]): rank for rank, l in enumerate(res.stdout.splitlines())}


def terms_of(query):
    return [t for t in re.findall(r"[\w-]+", query.lower()) if len(t) >= 2]


def search(index, query, roots, top):
    """Score = fzf header rank + IDF-weighted term hits (rare words like `retry_budget` outweigh common ones like `module`)."""
    import math
    entries = [(p, s) for p, e in index.items() for s in e["sections"]]
    lines = [header_line(p, s, roots) for p, s in entries]
    franks = fzf_ranks(query, lines)
    terms = terms_of(query)
    file_cache, bodies = {}, []
    for p, s in entries:
        if p not in file_cache:
            with open(p, encoding="utf-8", errors="replace") as f:
                file_cache[p] = f.read().split("\n")
        bodies.append("\n".join(file_cache[p][s["start"]:s["end"]]).lower())
    n = len(entries)
    idf = {t: math.log((n + 1) / (1 + sum(t in b for b in bodies))) for t in terms}
    total = sum(idf.values()) or 1.0
    scored = []
    for i, (p, s) in enumerate(entries):
        head, body = lines[i].lower(), bodies[i]
        head_w = sum(idf[t] for t in terms if t in head) / total
        body_w = sum(idf[t] for t in terms if t in body) / total
        if i not in franks and body_w < 0.5 and head_w == 0:
            continue
        score = 3.0 / (1 + franks[i] / 10) if i in franks else 0.0
        score += 2.0 * head_w + 3.0 * body_w
        score += min(1.0, sum(body.count(t) * idf[t] for t in terms) / (20 * max(idf.values() or [1])))
        scored.append((score, p, s, lines[i]))
    scored.sort(key=lambda x: -x[0])
    return scored[:top]


def snippet(path, section, max_chars):
    text = read_section(path, section)
    return text if len(text) <= max_chars else text[:max_chars].rsplit("\n", 1)[0] + "\n… [cut; --open for the full section]"
