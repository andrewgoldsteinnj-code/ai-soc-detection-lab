"""A tiny Elasticsearch client on the standard library. Localhost only."""
import json
import urllib.error
import urllib.request

BASE = "http://127.0.0.1:9200"
_OPENER = urllib.request.build_opener(urllib.request.ProxyHandler({}))  # never use a proxy


class EsError(Exception):
    pass


def call(method, path, body=None, raw=None, ctype="application/json"):
    data = raw if raw is not None else (None if body is None else json.dumps(body).encode())
    req = urllib.request.Request(BASE + path, data=data, method=method, headers={"Content-Type": ctype})
    try:
        with _OPENER.open(req, timeout=60) as resp:
            return json.load(resp)
    except urllib.error.HTTPError as exc:
        raise EsError(f"{method} {path}: {exc.code} {exc.read().decode()[:300]}") from exc
    except OSError as exc:
        raise EsError(f"cannot reach Elasticsearch at {BASE}: {exc}") from exc


MAPPING = {"mappings": {"properties": {
    "@timestamp": {"type": "date"},
    "agent": {"type": "keyword"}, "tool": {"type": "keyword"},
    "decision": {"type": "keyword"}, "reason": {"type": "keyword"},
    "event": {"properties": {"dataset": {"type": "keyword"}}}}}}


def load_sample(index, events):
    """Create `index` with keyword fields and bulk-load the events as the pipeline expects them."""
    try:
        call("DELETE", f"/{index}")
    except EsError:
        pass
    call("PUT", f"/{index}", MAPPING)
    lines = []
    for e in events:
        doc = {**e, "@timestamp": e["time"], "event": {"dataset": "agent_identity_lab.audit"}}
        lines += [json.dumps({"index": {}}), json.dumps(doc)]
    out = call("POST", f"/{index}/_bulk?refresh=true", raw=("\n".join(lines) + "\n").encode(),
               ctype="application/x-ndjson")
    if out.get("errors"):
        raise EsError("bulk load had errors: " + json.dumps(out)[:300])


def lucene_hits(index, query):
    out = call("POST", f"/{index}/_search", {"size": 0, "track_total_hits": True,
                                             "query": {"query_string": {"query": query}}})
    return out["hits"]["total"]["value"]


def esql_rows(index, query):
    q = query.replace("from * metadata", f"from {index} metadata", 1)
    out = call("POST", "/_query", {"query": q})
    return len(out["values"])
