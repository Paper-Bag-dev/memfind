# memfind: notes lookup skill for AI agents

Your agent reads the right ~1k tokens of your markdown notes instead of whole files.

memfind splits your notes at their headings and returns only the sections that match, with
path and line numbers. Measured on a real notes folder (about 450 files): the right note in the
top 3 for 10 of 10 lookups, with 88% fewer tokens than reading the whole note. No model calls,
no embeddings, no server.

## Before you use it
The memfind code ships with this plugin (plain Python 3, no dependencies). Tell memfind which
folders hold your notes once with `memfind --init <dir> [<dir> ...]`.

## What it does
- `memfind <words>`: top 3 matching sections
- `memfind -l <words>`: paths and headings only
- `memfind --open '<path>#<heading>'`: one full section

memfind is a general agent skill: the same tool and SKILL.md work with any agent that can use a
shell command.
