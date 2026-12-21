"""Builds the tree index: root -> file -> heading sections, each with a one-line gist.

Pure parsing (split_sections) is separate from disk walking and caching so it can be unit-tested.
The cache is rebuilt only when a file's mtime or size changes (per-file reuse).
"""
import json
import os
import re

HEADING = re.compile(r"^(#{1,6})\s+(.*\S)\s*$")
FRONTMATTER = re.compile(r"\A---\n.*?\n---\n", re.S)


def split_long_by_bullets(lines, s, limit):
    """A long section with top-level bullets (e.g. a log without headings) becomes one section per bullet."""
    span = lines[s["start"]:s["end"]]
    if sum(len(l) + 1 for l in span) <= limit:
        return [s]
    starts = [s["start"] + i for i, l in enumerate(span) if l.startswith("- ")]
    if len(starts) < 2:
        return [s]
    out = []
    intro = [l for l in lines[s["start"] + (1 if s["level"] else 0):starts[0]] if l.strip()]
    if intro:
        out.append({**s, "end": starts[0]})
    for j, st in enumerate(starts):
        end = starts[j + 1] if j + 1 < len(starts) else s["end"]
        label = re.sub(r"[*`]", "", lines[st][2:]).strip()[:60]
        out.append({"heading": (s["heading"] + " › " if s["level"] else "") + label, "level": s["level"] + 1,
                    "start": st, "end": end})
    return out


def split_sections(text, max_level, gist_chars, bullet_limit=None):
    """Split markdown at headings up to max_level. Returns [{heading, level, start, end, gist}] (0-based lines, end exclusive)."""
    lines = text.split("\n")
    fm = FRONTMATTER.match(text)
    first = fm.group(0).count("\n") if fm else 0
    sections, chain = [], []
    cur = {"heading": "(top)", "level": 0, "start": first}
    in_code = False
    for i in range(first, len(lines)):
        line = lines[i]
        if line.lstrip().startswith("```"):
            in_code = not in_code
        m = None if in_code else HEADING.match(line)
        if m and len(m.group(1)) <= max_level:
            cur["end"] = i
            sections.append(cur)
            level = len(m.group(1))
            chain = [c for c in chain if c[0] < level] + [(level, m.group(2))]
            cur = {"heading": " › ".join(h for _, h in chain), "level": level, "start": i}
    cur["end"] = len(lines)
    sections.append(cur)
    if bullet_limit:
        sections = [x for s in sections for x in split_long_by_bullets(lines, s, bullet_limit)]
    out = []
    for s in sections:
        body = [l.strip() for l in lines[s["start"]:s["end"]]]
        if s["level"]:
            body = body[1:]
        content = [l for l in body if l and not l.startswith(("```", "---", "> [!"))]
        if not content and s["heading"] == "(top)":
            continue
        s["gist"] = (content[0] if content else "")[:gist_chars]
        out.append(s)
    return out


def walk_markdown(roots, exclude_dirs):
    for root in roots:
        for dirpath, dirnames, filenames in os.walk(root):
            dirnames[:] = [d for d in dirnames if d not in exclude_dirs and not d.startswith(".")]
            for name in filenames:
                if name.endswith(".md"):
                    yield os.path.join(dirpath, name)


def build_index(cfg):
    """Return {path: {mtime, size, sections}} reusing cached entries for unchanged files."""
    cached = {}
    if os.path.exists(cfg["cache_file"]):
        try:
            with open(cfg["cache_file"], encoding="utf-8") as f:
                cached = json.load(f)
        except (OSError, ValueError):
            cached = {}
    index, changed = {}, False
    for path in walk_markdown(cfg["roots"], set(cfg["exclude_dirs"])):
        st = os.stat(path)
        old = cached.get(path)
        if old and old["mtime"] == st.st_mtime and old["size"] == st.st_size:
            index[path] = old
            continue
        with open(path, encoding="utf-8", errors="replace") as f:
            text = f.read()
        index[path] = {"mtime": st.st_mtime, "size": st.st_size,
                       "sections": split_sections(text, cfg["split_heading_max_level"], cfg["gist_chars"],
                                                   cfg.get("split_bullets_over_chars"))}
        changed = True
    if changed or set(index) != set(cached):
        os.makedirs(os.path.dirname(cfg["cache_file"]), exist_ok=True)
        tmp = cfg["cache_file"] + ".tmp"
        with open(tmp, "w", encoding="utf-8") as f:
            json.dump(index, f)
        os.replace(tmp, cfg["cache_file"])
    return index


def read_section(path, section):
    with open(path, encoding="utf-8", errors="replace") as f:
        lines = f.read().split("\n")
    return "\n".join(lines[section["start"]:section["end"]]).strip()
