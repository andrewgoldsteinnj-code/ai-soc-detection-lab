import json
import re
from pathlib import Path

import pytest

from soc import es, run

ROOT = Path(__file__).resolve().parent.parent
EXPECTED = json.loads((ROOT / "expected.json").read_text())
RULES = sorted(p.stem for p in (ROOT / "rules").glob("*.yml"))
SAMPLES = sorted(p.stem for p in (ROOT / "samples").glob("*.jsonl"))
RESULT = json.loads(sorted((ROOT / "results").glob("*.json"))[-1].read_text())


def test_expected_covers_every_sample_and_rule():
    assert sorted(EXPECTED["expected"]) == SAMPLES
    for sample, row in EXPECTED["expected"].items():
        assert sorted(row) == RULES


def test_reference_is_not_vacuous():
    fired = sum(n > 0 for row in EXPECTED["expected"].values() for n in row.values())
    assert fired >= 40  # many pairs fire, so agreement means something
    assert any(all(n == 0 for n in row.values()) for row in EXPECTED["expected"].values())  # and clean samples stay quiet


def test_every_rule_has_a_converted_query():
    esql = run.read_queries(ROOT / "queries/elastic-esql.txt")
    lucene = run.read_queries(ROOT / "queries/elastic-lucene.txt")
    assert sorted(esql) == RULES
    assert sorted(lucene) == [r for r in RULES if r != "lab_agent_deny_burst"]  # a correlation has no Lucene form


def test_committed_run_covers_every_pair_and_agrees_with_the_reference():
    assert len(RESULT["rows"]) == len(SAMPLES) * len(RULES)
    for r in RESULT["rows"]:
        assert r["reference"] == EXPECTED["expected"][r["sample"]][r["rule"]]
        assert run.agree(r, "lucene") and run.agree(r, "esql"), r
    assert RESULT["lab_commit"] == EXPECTED["lab_commit"]


def test_framework_map_ids_come_from_the_rules():
    text = (ROOT / "mapping/framework-map.md").read_text()
    rules = " ".join((ROOT / "rules" / f"{r}.yml").read_text() for r in RULES)
    for i in re.findall(r"AML\.T\d{4}(?:\.\d{3})?", text):
        assert i in rules, i


def test_no_em_dashes():
    for path in [*ROOT.glob("*.md"), *ROOT.glob("mapping/*.md"), *ROOT.glob("soc/*.py"), *ROOT.glob("scripts/*.py"), *ROOT.glob("tests/*.py")]:
        assert chr(0x2014) not in path.read_text(encoding="utf-8"), path


def test_readme_credit_line_makes_no_review_claim():
    text = (ROOT / "README.md").read_text(encoding="utf-8")
    assert "Built with Claude Code." in text
    assert "reviewed by Andrew" not in text


def _es_up():
    try:
        es.call("GET", "/")
        return True
    except es.EsError:
        return False


@pytest.mark.skipif(not _es_up(), reason="Elasticsearch is not running at 127.0.0.1:9200")
def test_live_comparison_can_fail():
    """A wrong query must show up as a disagreement, so the comparison is not a rubber stamp."""
    sample = "case-01-direct-publish"
    events = [json.loads(l) for l in (ROOT / "samples" / f"{sample}.jsonl").read_text().splitlines()]
    es.load_sample("soc-selftest", events)
    lucene = run.read_queries(ROOT / "queries/elastic-lucene.txt")["lab_agent_tool_outside_allowlist"]
    good = es.lucene_hits("soc-selftest", lucene)
    bad = es.lucene_hits("soc-selftest", "NOT (" + lucene + ")")
    assert good > 0 and bad != good
    row = {"reference": EXPECTED["expected"][sample]["lab_agent_tool_outside_allowlist"], "lucene": bad}
    assert not run.agree({**row, "lucene": 0}, "lucene")
