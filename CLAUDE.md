# AI SOC detection lab: rules for Claude Code

Read DECISIONS.md before starting work. Log finished work in PROGRESS.md.

## Rules
- Build fresh. No rules, logs or client details from any company or college. All log data is synthetic and comes from the Agent Identity Lab.
- No secrets ever. Never commit keys, tokens or .env files.
- Elasticsearch runs on 127.0.0.1 only, in Docker, with lab data only. Nothing here points at a real SIEM or account.
- Plain writing: no em dashes, no filler. `tests/test_lab.py` checks the em dash rule.
- `rules/`, `samples/` and `queries/` are copies from agent-identity-lab (see SOURCES.md). Do not edit them by hand. Change them in the lab, recopy, and rerun `scripts/make_expected.py` and `python -m soc.run`.
- Framework IDs (ATLAS, ATT&CK, OWASP) are checked against the source before they go in. If not checked, say so in the file.
- The README says it was built with Claude Code and reviewed by Andrew Goldstein, and lists known limits.
- Andrew reviews and merges every change. Ask before adding any dependency, license agreement or anything that costs money. Splunk needs a license click-through, so it is not used without Andrew's OK.
- Small and done beats big. New ideas go in NEXT.md.

## Workflow
- Work on a feature branch and open a draft PR. Never push to main.
- Tests must pass before finishing: `python -m pytest -q`.
- Before every push or PR, run `scripts/check.sh` and paste its summary block into the PR description. GitHub Actions may be unavailable, so don't rely on it.
- Setup: `pip install -r requirements-dev.txt`. Start Elasticsearch: `docker compose -f compose.yml up -d`.
