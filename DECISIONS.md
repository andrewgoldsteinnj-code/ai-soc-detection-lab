# Decisions

## D1: run the lab's existing rules in a real SIEM, do not write new ones (Dec 15)
Issue #25 asked for Sigma rules in Splunk or Elastic. The Identity Lab already has 9 agent-abuse rules, samples and converted queries, never run in a SIEM. The useful gap is the run.

## D2: Elasticsearch, not Splunk (Dec 15)
Elasticsearch 8.19.0 is on Docker Hub and needs no license click-through. Splunk's image is 7.8 GB and requires accepting Splunk's terms, which is Andrew's call. I pulled it once to check, then deleted it.

## D3: the reference is the lab's Python matcher (Dec 15)
`expected.json` holds what the lab's own matcher returns per rule per sample. The SIEM results are compared with it. It is not an independent ground truth, so this shows the conversion is faithful, not that the rules are right.

## D4: keyword mappings (Dec 15)
Audit fields are keyword type, plus a date for the timestamp and `event.dataset`, which the lab's pipeline adds to every query. See README limits.

## D5: compare fired or not, and exact counts (Dec 15)
`soc.run.agree` checks fired or not. The committed results also matched on exact counts for all 243 pairs, and a test would catch a change in either.

## D6: ATT&CK links are judgment, and mostly absent (Dec 15)
Five rules get an ATT&CK technique. The other four say "none fits well" because they do not.
