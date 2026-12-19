"""Offline export structure checks; these do not exercise n8n."""
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
expected = {
    "lead-qualification.json": 17,
    "lead-qualification-error-handler.json": 3,
}
for filename, count in expected.items():
    path = ROOT / "workflows" / filename
    raw = path.read_text()
    obj = json.loads(raw)
    assert len(obj["nodes"]) == count, filename
    assert not obj["active"] and not obj["pinData"], filename
    assert not {"id", "versionId", "meta"} & obj.keys(), filename
    assert "errorWorkflow" not in obj["settings"], filename
    assert not obj["settings"].get("availableInMCP"), filename
    names = {n["name"] for n in obj["nodes"]}
    assert len(names) == count, filename
    for n in obj["nodes"]:
        assert "credentials" not in n, n["name"]
        if n["type"] == "n8n-nodes-base.postgres":
            assert n["parameters"]["options"]["queryReplacement"].startswith("={{ [ "), n["name"]
    for source, kinds in obj["connections"].items():
        assert source in names, source
        for ports in kinds.values():
            for targets in ports:
                for target in targets:
                    assert target["node"] in names, target
    assert not re.search(r"(?:sk-[A-Za-z0-9_-]{15,}|gh[pousr]_[A-Za-z0-9_]{15,}|-----BEGIN [A-Z ]+PRIVATE KEY-----)", raw)
    print(f"PASS {filename}: {count} nodes, connections valid, no credential references.")
