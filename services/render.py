"""Render the small service-dashboard specifications for Grafana file provisioning."""
import json
import sys
from pathlib import Path

import yaml
import readout_path


def render(source):
    spec = yaml.safe_load(source.read_text())
    if "paths" in spec:
        return readout_path.render(spec)
    panels = []
    for i, (title, unit, expr) in enumerate(spec["panels"]):
        panels.append({
            "id": i + 1, "title": title, "type": "timeseries",
            "datasource": {"type": "prometheus", "uid": "prometheus-uid"},
            "gridPos": {"x": 12 * (i % 2), "y": 8 * (i // 2), "w": 12, "h": 8},
            "fieldConfig": {"defaults": {"unit": unit}, "overrides": []},
            "targets": [{"refId": "A", "expr": expr}],
        })
    return {"uid": spec["uid"], "title": spec["title"], "schemaVersion": 40,
            "refresh": "5s", "time": {"from": "now-15m", "to": "now"}, "panels": panels}


if __name__ == "__main__":
    dest = Path(sys.argv[1])
    dest.mkdir(parents=True, exist_ok=True)
    for source in sorted(Path(__file__).with_name("dashboards").glob("*.yml")):
        (dest / source.with_suffix(".json").name).write_text(json.dumps(render(source)))
