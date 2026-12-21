# memfind: notes lookup skill for AI agents

Your agent reads the right ~1k tokens of your markdown notes instead of whole files.

memfind splits your notes at their headings and returns only the sections that match, with
path and line numbers. Measured on a real notes folder (about 450 files): the right note in the
top 3 for 10 of 10 lookups, with 88% fewer tokens than reading the whole note. No model calls,
no embeddings, no server.

## Setup
1. Install the memfind command-line tool: `pipx install memfind` (or `pip install memfind`)
2. Install this plugin. The agent then uses memfind for notes lookups on its own; on first use it
   asks which folders hold your notes.

## What it does
- `memfind <words>`: top 3 matching sections
- `memfind -l <words>`: paths and headings only
- `memfind --open '<path>#<heading>'`: one full section

memfind is a general agent skill: the same CLI and SKILL.md work with Codex, Cursor, Aider,
Gemini CLI and any agent that can run a command.

Source, benchmark and details: https://github.com/Paper-Bag-dev/memfind
