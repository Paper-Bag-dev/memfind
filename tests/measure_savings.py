"""Savings check on your own notes: for real lookups, compare what memfind prints with
reading the whole note that holds the answer.

Cases come from $MEMFIND_CASES or ~/.config/memfind/cases.json (kept out of the repo,
since they name your notes):
    [{"query": "deploy rollback steps", "expect": "~/notes/ops/deploy.md"}, ...]
Tokens ~= chars / 4 (no tokenizer call). A hit = the expected note is in the top 3.
"""
import json, os, subprocess, sys

path = os.path.expanduser(os.environ.get("MEMFIND_CASES") or "~/.config/memfind/cases.json")
if not os.path.exists(path):
    sys.exit(f"no cases file at {path}; see the docstring")
cases = json.load(open(path, encoding="utf-8"))
cli = [sys.executable, "-m", "memfind"]
tot_m = tot_f = hits = 0
print(f"{'query':40} {'hit':4} {'memfind tok':>11} {'whole note tok':>14}")
for c in cases:
    exp = os.path.expanduser(c["expect"])
    out = subprocess.run(cli + c["query"].split(), capture_output=True, text=True,
                         cwd=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))).stdout
    full = os.path.getsize(exp)
    hit = exp in out
    hits += hit; tot_m += len(out); tot_f += full
    print(f"{c['query'][:40]:40} {'yes' if hit else 'NO':4} {len(out)//4:>11} {full//4:>14}")
print(f"\nhit@3: {hits}/{len(cases)}   tokens: memfind {tot_m//4}  vs whole notes {tot_f//4}"
      f"  ->  {100*(1-tot_m/tot_f):.0f}% less")
