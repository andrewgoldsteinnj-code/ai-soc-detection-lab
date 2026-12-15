"""Write expected.json: which rules the lab's own Python Sigma matcher raises on each sample.

Run it with a Python that has the lab's dependencies, pointing at the lab:
    python scripts/make_expected.py --lab /path/to/agent-identity-lab

The matcher is the lab's `detections.sigma_eval`. It is the reference the Elasticsearch
results are compared with. Nothing from the lab is copied into this repo's code.
"""
import argparse
import hashlib
import json
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--lab", required=True, type=Path)
    lab = ap.parse_args().lab.resolve()
    sys.path.insert(0, str(lab))
    from detections.sigma_eval import evaluate, load_rules  # the lab's matcher

    rule_files = sorted((ROOT / "rules").glob("*.yml"))
    rules = {p.stem: load_rules([p])[0] for p in rule_files}
    expected = {}
    for sample in sorted((ROOT / "samples").glob("*.jsonl")):
        events = [json.loads(l) for l in sample.read_text(encoding="utf-8").splitlines()]
        # a correlation rule needs its base rule to count, so give the matcher every rule
        counts = evaluate(list(rules.values()), events)
        expected[sample.stem] = {stem: counts.get(rule["title"], 0) for stem, rule in rules.items()}
    commit = subprocess.run(["git", "-C", str(lab), "rev-parse", "HEAD"], capture_output=True, text=True).stdout.strip()
    out = {"lab_commit": commit, "meaning": "number of hits the lab's Python matcher gives per rule per sample", "expected": expected}
    (ROOT / "expected.json").write_text(json.dumps(out, indent=2) + "\n", encoding="utf-8")
    print("wrote expected.json:", len(expected), "samples x", len(rules), "rules; lab", commit[:7])


if __name__ == "__main__":
    main()
