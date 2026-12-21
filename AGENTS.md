# Using memfind from any agent

memfind is a command-line tool, so any agent that can run shell commands can use it
(Codex, Cursor, Aider, Gemini CLI, Claude Code, your own).

Add this to the agent's instructions (AGENTS.md, CLAUDE.md, system prompt):

    For anything in my notes, run `memfind <distinctive words>` first; it prints the top
    matching sections with path#heading and line numbers. Use `memfind --open '<path>#<heading>'`
    for one full section. Re-query with new words instead of reading whole files.

Agents that load SKILL.md skills (Codex, Claude Code): copy `skills/memfind/` into the
agent's skills folder (for Codex `~/.codex/skills/`, or `.agents/skills/` in a repo).
