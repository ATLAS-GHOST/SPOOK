"""Compile operator-authored topology templates into an instant Prometheus edge table."""
import json


DS = {"type": "prometheus", "uid": "prometheus-uid"}
METRIC = "a_ghost_metric_value_ratio"
HEART = 'name="readout.heartbeat_seconds"'
KEY = "worker,backend,rx_interface,tx_interface"
RATES = {"rx": "rx.packets_per_second", "tx": "tx.packets_per_second",
         "ml": "ml.inference_batches_per_second"}


def tag(expr, key, value):
    if value.startswith("$"):
        return f'label_join({expr}, "{key}", "", "{value[1:]}")'
    return f'label_replace({expr}, "{key}", {json.dumps(value)}, "", ".*")'


def render(spec):
    # One exclusive acquisition per IGX. Choose the newest heartbeat during handover.
    live = f'topk(1, ({METRIC}{{{HEART}}} > 0) > time() - 10)'
    groups = [({"worker": mode}, edges) for mode, edges in spec["paths"].items()]
    groups += [(branch.get("when", {}), branch["edges"]) for branch in spec["branches"]]
    rows = []
    for conditions, edges in groups:
        match = "".join(f',{k}={json.dumps(v)}' for k, v in conditions.items())
        selected = f'({live} and {METRIC}{{{HEART},rx_memory=~"GPU|host"{match}}})'
        for source, target, signal in edges:
            expr = selected
            if "$model_node" in (source, target):
                expr = f'label_join({expr}, "model_node", " / batch ", "model", "model_batch")'
                expr = f'label_replace({expr}, "model_node", "TensorRT: $1", "model_node", "(.*)")'
            if "TX buffers" in (source, target):
                expr = f'label_replace({expr}, "buffer_node", "$1 TX buffers", "tx_memory", "(.+)")'
            for key, value in (("source", source), ("target", target)):
                expr = tag(expr, key, "$buffer_node" if value == "TX buffers" else value)
            expr = tag(expr, "stage", signal)
            if signal == "control":
                expr = tag(expr, "strokeDasharray", "5,4")
            rows.append(expr)
    edges = 'label_join((' + ' or '.join(rows) + '), "id", " -> ", "source", "target")'
    activity = []
    for stage, metric in RATES.items():
        rate = f'max by ({KEY}) ({METRIC}{{name="{metric}"}} > 0)'
        activity.append(tag(rate, "stage", stage))
    active = " or ".join(activity)
    # Set operators keep configured edges even if rate samples are absent.
    # Attach colors once per activity group, not once per packet or model score.
    colors = (tag(f'({active})', "color", "green") + " or on (" + KEY + ",stage) (" +
              " or ".join(tag(tag(live, "stage", stage), "color", color)
                          for stage, color in [("rx", "gray"), ("tx", "gray"),
                                               ("ml", "gray"), ("control", "blue")]) + ")")
    query = f'max by (id,source,target,color,strokeDasharray) (({edges}) * on ({KEY},stage) group_left(color) (0 * ({colors}) + 1))'
    status = (f'label_join({live}, "status", " / ", "worker", "backend", "inference")'
              ' or on () ' + tag('vector(0)', 'status', 'No active readout'))
    return {"uid": spec["uid"], "title": spec["title"], "schemaVersion": 40,
            "refresh": "5s", "time": {"from": "now-5m", "to": "now"}, "panels": [
                {"id": 1, "type": "stat", "title": "Acquisition", "datasource": DS,
                 "gridPos": {"x": 0, "y": 0, "w": 24, "h": 3},
                 "options": {"textMode": "name", "colorMode": "none"},
                 "targets": [{"refId": "A", "instant": True, "range": False,
                              "expr": status, "legendFormat": "{{status}}"}],
                 "fieldConfig": {"defaults": {"noValue": "No active readout"}, "overrides": []}},
                {"id": 2, "type": "nodeGraph", "title": "Live data path", "datasource": DS,
                 "description": "Green: observed packet or inference activity. Gray: configured, waiting. Dashed blue: CPU queue control, not a payload copy. Score-file activity is inferred from completed batches, not a disk-write measurement.",
                 "gridPos": {"x": 0, "y": 3, "w": 24, "h": 17},
                 "targets": [{"refId": "edges", "instant": True, "range": False,
                              "format": "table", "expr": query}]}]}
