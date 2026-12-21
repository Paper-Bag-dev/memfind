# memfind privacy

memfind runs entirely on your computer. It reads the markdown folders you choose, keeps a small
index of headings in `~/.cache/memfind/`, and prints matching sections to the agent that asked.

- It sends nothing over the network: no telemetry, no analytics, no model or API calls.
- It collects, stores, and shares no personal data. The only things it writes are its own
  index and its settings file (`~/.config/memfind/config.json`).
- What you do with the printed sections is up to the agent you use, under that agent's own
  privacy terms.

Questions: https://github.com/Paper-Bag-dev/memfind/issues
