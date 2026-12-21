---
name: memfind
description: Default way to look anything up in the user's markdown notes, docs or memory files. Returns the top matching sections (~1k tokens) instead of whole files. Use before reading any note, for "what did we decide / where is / what was the fix / how do we", past work, runbooks, rules.
---

# memfind: section lookup over notes

Use it for every notes lookup. Read a whole file only when the sections aren't enough.

## Run
- `memfind <words>` if `memfind` is on PATH (pip install), else
  `python3 <this skill's base directory>/memfind.py <words>` (bundled, no install).

## First use
If it prints results from the wrong folders, or nothing, ask the user which folders hold their
notes, then run `memfind --init <dir> [<dir> ...]` once (writes `~/.config/memfind/config.json`).

## Commands
- `memfind <words>`: top 3 sections (path#heading, lines, up to 1,200 chars each)
- `memfind -l <words>`: paths + headings only (~130 tokens); pick one, then `--open`
- `memfind --open '<path>#<heading>'`: one full section
- `memfind -n 5 -c 600 <words>`: more hits, shorter text

## How to query
Use the distinctive words (ticket key, service, person, tool name). If the first hop misses,
query again with words from what came back. Two or three hops still cost far less than reading
one big note.
