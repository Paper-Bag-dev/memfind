# memfind

**Your AI agent reads 88% fewer tokens from your notes and still finds the answer.**
A general agent skill: a plain CLI plus a SKILL.md that any coding agent can use
(Codex, Cursor, Aider, Gemini CLI, Claude Code, your own). Claude Code also gets it as a plugin.

**Claude Code** (plugin):

    /plugin install memfind --marketplace Paper-Bag-dev/memfind

On older Claude Code: `/plugin marketplace add Paper-Bag-dev/memfind`, then `/plugin install memfind@memfind`.

**Any other agent** (CLI):

    pip install memfind            # or: pipx install memfind
    memfind --init ~/notes          # the folders that hold your notes

then add one line to its instructions, see [AGENTS.md](AGENTS.md).

When your agent needs something from your notes, it usually opens the whole
file: 5k, 10k, 30k tokens to find one paragraph. `memfind` splits your markdown notes at
their headings and returns only the sections that match, about 1k tokens in all, with the
path and line numbers to open more.

    $ memfind deploy rollback staging
    == ~/notes/ops/deploy.md#Deploy › Rollback › Staging  (lines 88-104)
    - Roll back with `helm rollback api 0` ...

No model calls, no embeddings, no server, no dependencies beyond Python and (optionally) `fzf`.
The index updates itself, per file, when a note changes.

## Why it's useful
Measured on a real working notes folder (about 450 markdown files, 6,000 sections: tickets, runbooks,
decision logs), comparing what memfind prints with reading the note that holds the answer:

| Test | Result |
|---|---|
| 10 single lookups (one fact each) | right note in the top 3: **10/10**; **88% fewer tokens** |
| 5 questions needing facts from 2-3 notes, answered by re-querying | **6.6k tokens vs 43k** for whole notes (**85% less**) |

**Against grep** (what an agent does without memfind), same 10 lookups, no model calls
(`python tests/bench_grep.py` runs it on your own cases):

| Strategy | Tokens read | Reached the right note |
|---|---|---|
| grep word list, then read the best-ranked files whole | 317k | 6/10 |
| grep the rarest word, 10 lines of context, every file | 600k | 10/10 |
| careful agent: grep the rarest word, 3 lines of context, top 3 files | 114k | 6/10 |
| open the right note directly (if you already knew which) | 65k | 10/10 |
| **memfind** | **7.6k** | **10/10** |

Grep misses because common words (a product name, "bot") match hundreds of notes, and
ranking files by word count picks the wrong ones. memfind ranks *sections*, weights rare
words higher and matches headings, so the right part comes first. Caveats: one person's
notes, 10 lookups they chose; "reached" means the right note is in the output, not that an
agent then answered correctly; the grep strategies are simulated, and an agent could
recover from a miss by searching again (spending more).

- **Cheaper and longer sessions.** Less of the context window goes on notes, so an agent
  keeps more room for the actual work, and context compaction comes later.
- **Better answers.** The agent sees the section that matters, not 30k tokens of nearby text.
- **Built for agents.** Output is plain text in a stable shape (`path#heading (lines a-b)`), so
  an agent can follow up with `--open` or read exact lines.
- **Typo-tolerant names, exact facts.** `fzf` fuzzy-matches the path and heading;
  IDF-weighted word hits find facts buried under a vague heading (a rare word like
  `retry_budget` outranks a common one like `module`).
- **Handles messy notes.** Long logs with no headings are split per top-level bullet, so a
  28 KB running log doesn't come back as one cut-off blob. Code fences are never mistaken
  for headings.

## Setup details
- The skill makes the agent use memfind for notes lookups on its own. On first use
  it asks which folders hold your notes and runs `memfind --init` for you.
- `brew install fzf` (or your package manager) adds fuzzy matching on paths and headings;
  without it memfind ranks by word hits only.
- Codex and other agents that load SKILL.md skills: copy `skills/memfind/` into their skills
  folder. Agents without skills: one line in AGENTS.md, see [AGENTS.md](AGENTS.md).

## Commands
| Command | Output |
|---|---|
| `memfind <words>` | top 3 sections, up to 1,200 chars each |
| `memfind -l <words>` | paths and headings only (~130 tokens) |
| `memfind --open '<path>#<heading>'` | one full section |
| `memfind -n 5 -c 600 <words>` | more hits, shorter text |
| `memfind --stats` | files, sections, size indexed |
| `memfind --init DIR...` | set the folders to index |

## Config
`~/.config/memfind/config.json` (or `$MEMFIND_CONFIG`); every key is optional:

    {
      "roots": ["~/notes"],
      "exclude_dirs": [".git", ".obsidian", "node_modules", "__pycache__", ".trash"],
      "split_heading_max_level": 3,
      "gist_chars": 140,
      "default_top": 3,
      "default_max_chars": 1200,
      "cache_file": "~/.cache/memfind/index.json",
      "split_bullets_over_chars": 3000
    }

## How it works
1. **Index** (`index.py`): each note is split at headings up to `###` into sections, each with
   its heading chain (`A › B › C`) and a one-line gist. Long heading-less sections split per
   top-level bullet. The index is cached and rebuilt only for files whose mtime or size changed.
2. **Rank** (`rank.py`): score = fzf rank of `path › heading › gist` + IDF-weighted query
   words in the heading and the body. Deterministic.
3. **Print** (`cli.py`): the top sections, each cut at a line boundary with a pointer to `--open`.

## Measure it on your notes
    python -m unittest discover -s tests
    python tests/measure_savings.py    # your own query -> expected-note cases, see the file

MIT license.
