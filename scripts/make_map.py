"""Write mapping/framework-map.md: each rule, its ATLAS and OWASP IDs (read from the rule text), and ATT&CK where one fits.

    python scripts/make_map.py --atlas ATLAS.yaml --attack enterprise-attack.json

ATLAS names come from ATLAS.yaml and ATT&CK names from the STIX bundle, so an ID that does not exist stops the script.
ATT&CK links below are my judgment, kept short on purpose. Most agent abuse has no good ATT&CK technique.
"""
import argparse
import json
import re
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parent.parent
ATTACK = {  # rule stem -> ATT&CK IDs (judgment)
    "lab_forged_or_foreign_token": ["T1606"],
    "lab_tool_name_hidden_characters": ["T1027"],
    "lab_tool_name_oversized": ["T1499"],
    "lab_invalid_request": ["T1499"],
    "lab_agent_card_rejected": ["T1195"],
}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--atlas", required=True)
    ap.add_argument("--attack", required=True)
    a = ap.parse_args()
    atlas = {t["id"]: t["name"] for m in yaml.safe_load(open(a.atlas))["matrices"] for t in m["techniques"]}
    stix = json.load(open(a.attack))["objects"]
    attack = {}
    version = next(o["x_mitre_version"] for o in stix if o.get("type") == "x-mitre-collection")
    for o in stix:
        if o.get("type") == "attack-pattern" and not o.get("revoked") and not o.get("x_mitre_deprecated"):
            for ref in o.get("external_references", []):
                if ref.get("source_name") == "mitre-attack":
                    attack[ref["external_id"]] = o["name"]
    rows = ["| Rule | MITRE ATLAS | OWASP | MITRE ATT&CK |", "|---|---|---|---|"]
    for path in sorted((ROOT / "rules").glob("*.yml")):
        text = re.sub(r"\s+", " ", yaml.safe_load(path.read_text())["description"])
        ids = sorted(set(re.findall(r"AML\.T\d{4}(?:\.\d{3})?", text)))
        for i in ids:
            if i not in atlas:
                raise SystemExit(f"{path.name}: {i} is not in ATLAS.yaml")
        owasp = sorted(set(re.findall(r"LLM\d\d:2025|ASI\d\d", text)))
        att = ATTACK.get(path.stem, [])
        for i in att:
            if i not in attack:
                raise SystemExit(f"{i} is not an active ATT&CK technique")
        rows.append(f"| {path.stem} | {'; '.join(f'{i} {atlas[i]}' for i in ids) or 'none fits'} | "
                    f"{', '.join(owasp) or 'none'} | {'; '.join(f'{i} {attack[i]}' for i in att) or 'none fits well'} |")
    body = ("# Framework map\n\nATLAS IDs and names are checked against `ATLAS.yaml` 5.6.0 (a dist file whose header says it is deprecated). "
            "ATT&CK IDs and names are checked against the enterprise ATT&CK STIX bundle, version " + version + " as the bundle reports it. OWASP IDs are copied from the rule text "
            "and are NOT checked against the OWASP site, which could not be reached. The ATT&CK links are my judgment; "
            "most agent abuse has no good ATT&CK technique, so most rules say so.\n\n" + "\n".join(rows) + "\n")
    (ROOT / "mapping/framework-map.md").write_text(body, encoding="utf-8")
    print(body)


if __name__ == "__main__":
    main()
