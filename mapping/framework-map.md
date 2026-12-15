# Framework map

ATLAS IDs and names are checked against `ATLAS.yaml` 5.6.0 (a dist file whose header says it is deprecated). ATT&CK IDs and names are checked against the enterprise ATT&CK STIX bundle, version 20.1 as the bundle reports it. OWASP IDs are copied from the rule text and are NOT checked against the OWASP site, which could not be reached. The ATT&CK links are my judgment; most agent abuse has no good ATT&CK technique, so most rules say so.

| Rule | MITRE ATLAS | OWASP | MITRE ATT&CK |
|---|---|---|---|
| lab_agent_card_rejected | AML.T0010 AI Supply Chain Compromise; AML.T0109 AI Supply Chain Rug Pull | ASI04, ASI07 | T1195 Supply Chain Compromise |
| lab_agent_deny_burst | AML.T0053 AI Agent Tool Invocation | LLM01:2025, LLM06:2025 | none fits well |
| lab_agent_tool_outside_allowlist | AML.T0051.001 Indirect; AML.T0053 AI Agent Tool Invocation | LLM01:2025, LLM06:2025 | none fits well |
| lab_agent_unknown_tool | AML.T0053 AI Agent Tool Invocation | LLM01:2025, LLM06:2025 | none fits well |
| lab_forged_or_foreign_token | none fits | ASI03, LLM06:2025 | T1606 Forge Web Credentials |
| lab_invalid_request | AML.T0029 Denial of AI Service | LLM10:2025 | T1499 Endpoint Denial of Service |
| lab_tool_call_denied | none fits | none | none fits well |
| lab_tool_name_hidden_characters | AML.T0068 LLM Prompt Obfuscation | LLM01:2025 | T1027 Obfuscated Files or Information |
| lab_tool_name_oversized | AML.T0029 Denial of AI Service | LLM10:2025 | T1499 Endpoint Denial of Service |
