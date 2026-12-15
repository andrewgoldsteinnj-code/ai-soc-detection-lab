# Sources

Copied unchanged from [agent-identity-lab](https://github.com/andrewgoldsteinnj-code/agent-identity-lab) at commit `f4f5cf255ffb867ef142c45f9dce8382110a6e40`.

| Here | There |
|---|---|
| `rules/*.yml` (9 Sigma rules) | `detections/rules/` |
| `samples/*.jsonl` (27 audit logs the lab produced) | `detections/samples/` |
| `queries/elastic-lucene.txt`, `queries/elastic-esql.txt` | `detections/converted/` (made with sigma-cli by the lab) |
| `queries/pipeline-elastic.yml` | `detections/pipelines/elastic.yml` |

`expected.json` is made here by `scripts/make_expected.py`, which runs the lab's own Python Sigma matcher (`detections/sigma_eval.py`) on the samples. Nothing of the lab's code is copied.
