"""Load every sample into Elasticsearch, run the converted queries, compare with expected.json.

    python -m soc.run          (Elasticsearch must be up at 127.0.0.1:9200; see compose.yml)
"""
import json
import re
import sys
from datetime import datetime, timezone
from pathlib import Path

from soc import es

ROOT = Path(__file__).resolve().parent.parent


def read_queries(path):
    """{rule stem: query text} from a converted queries file. A rule with several queries keeps the last one."""
    out = {}
    for block in re.split(r"^### ", path.read_text(encoding="utf-8"), flags=re.M)[1:]:
        head, _, rest = block.partition("\n")
        stem = Path(head.split(" ")[0]).stem
        out[stem] = rest.strip()
    return out


def run():
    expected = json.loads((ROOT / "expected.json").read_text(encoding="utf-8"))
    lucene = read_queries(ROOT / "queries/elastic-lucene.txt")
    esql = read_queries(ROOT / "queries/elastic-esql.txt")
    version = es.call("GET", "/")["version"]["number"]
    rows = []
    for sample in sorted(expected["expected"]):
        index = "soc-" + sample
        events = [json.loads(l) for l in (ROOT / "samples" / f"{sample}.jsonl").read_text(encoding="utf-8").splitlines()]
        es.load_sample(index, events)
        for rule, want in expected["expected"][sample].items():
            got_lucene = es.lucene_hits(index, lucene[rule]) if rule in lucene else None
            got_esql = es.esql_rows(index, esql[rule])
            rows.append({"sample": sample, "rule": rule, "reference": want, "lucene": got_lucene, "esql": got_esql})
    return {"elasticsearch": version, "lab_commit": expected["lab_commit"],
            "run_at": datetime.now(timezone.utc).isoformat(timespec="seconds"), "rows": rows}


def agree(row, key):
    """Same answer on the question that matters: did the rule fire?"""
    return row[key] is None or (row[key] > 0) == (row["reference"] > 0)


def main():
    data = run()
    out = ROOT / "results" / f"{data['run_at'][:10]}-es-{data['elasticsearch']}.json"
    out.write_text(json.dumps(data, indent=2) + "\n", encoding="utf-8")
    bad = [r for r in data["rows"] if not (agree(r, "lucene") and agree(r, "esql"))]
    print(f"{len(data['rows'])} sample/rule pairs, Elasticsearch {data['elasticsearch']}; fired/not-fired disagreements: {len(bad)}")
    for r in bad:
        print("  ", r)
    print("wrote", out)
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
