# AI SOC detection lab

The [Agent Identity Lab](https://github.com/andrewgoldsteinnj-code/agent-identity-lab) ships 9 Sigma rules that catch agent abuse in its tool server's audit log, and queries converted from them for Elastic. Until now those queries had never run in a real Elasticsearch. This repo runs them there and checks them against the rules.

## What it shows
- **243 checks.** 27 attack and benign audit logs from the lab, each loaded into a real Elasticsearch 8.19.0 and queried with each of the 9 rules.
- **Same answer as the rules, every time.** The Lucene and ES|QL queries gave the same hit counts as the lab's own Python Sigma matcher on all 243 pairs: 52 pairs fire and 191 stay quiet.
- **It can fail.** A test turns one query inside out and checks the comparison flags it.
- **Framework map.** [mapping/framework-map.md](mapping/framework-map.md): each rule's ATLAS and OWASP IDs, and ATT&CK where one fits. ATLAS and ATT&CK IDs were checked against the data files. Most agent abuse has no good ATT&CK technique and the table says so.

## Run it
```
docker compose -f compose.yml up -d        # Elasticsearch on 127.0.0.1:9200
pip install -r requirements-dev.txt
python -m soc.run                          # loads samples, runs queries, writes results/
python -m pytest -q
```

## Known limits
- **Elastic only.** Splunk Enterprise needs a license click-through and a 7.8 GB image, so it was not run. Sentinel (KQL) was not run either. NEXT.md has both.
- **A mapping choice.** I mapped the audit fields as keyword fields, the way an ECS-style pipeline would. A deployment that maps them as analyzed text could get different hits.
- **Small logs.** The samples are the lab's own, 27 files of a few lines each. This shows the conversion is faithful. It says nothing about false alarms at the volume of a real SOC.
- **Burst rule.** The 3-denies-in-5-minutes rule uses fixed 5-minute buckets in ES|QL and sliding windows in the Python matcher. They agree on these samples. They can differ when a burst straddles a bucket edge. Not tested.
- **No new rules.** All 9 rules come from the lab. This repo adds the real-SIEM run and the framework map.
- Security is off in this Elasticsearch, since it is localhost and lab data only. Do not reuse the compose file anywhere else.
- OWASP IDs are copied from the rule text and not checked against the OWASP site.

Built with Claude Code, reviewed by Andrew Goldstein.
