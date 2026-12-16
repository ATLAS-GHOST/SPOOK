"""Emit promtool fixtures for the actual graph query (including idle and stale)."""
from pathlib import Path
import yaml
from render import render


def fixtures():
    panels = render(Path(__file__).with_name("dashboards") / "readout-path.yml")["panels"]
    graph = panels[1]["targets"][0]["expr"]
    status = panels[0]["targets"][0]["expr"]
    tests = []
    for mode in ("loopback", "rx_fpga"):
        for backend in ("dpdk", "ibverbs"):
            for ml in (True, False):
                attrs = f'worker="{mode}",backend="{backend}",rx_interface="rx",tx_interface="tx"'
                def series(metric, extra=""):
                    return f'a_ghost_metric_value_ratio{{name="{metric}",{attrs}{extra}}}'
                enabled = "enabled" if ml else "disabled"
                memory = "host" if backend == "dpdk" else "GPU"
                labels = (f',rx_memory="GPU",tx_memory="{memory}",inference="{enabled}",'
                          f'model="test.engine",model_batch="42",score_storage="{enabled}"')
                inputs = [{"series": series("readout.heartbeat_seconds", labels), "values": "0 60"},
                          {"series": series("rx.packets_per_second"), "values": "0 20"},
                          {"series": series("ml.inference_batches_per_second"), "values": "0 2"}]
                edges = [("CPU queue control", "RX NIC", "blue"), ("RX NIC", "GPU memory", "green")]
                if mode == "loopback":
                    nodes = ["CPU-paced TX", memory + " TX buffers", "TX NIC", "Physical QSFP loopback", "RX NIC"]
                    edges += [(a, b, "green" if b == "RX NIC" else "gray") for a, b in zip(nodes, nodes[1:])]
                else:
                    edges.append(("External FPGA", "RX NIC", "green"))
                tail = (["GPU memory", "CUDA batch packing", "TensorRT: test.engine / batch 42",
                         "Anomaly scores", "Score file"] if ml else ["GPU memory", "Release RX buffers"])
                edges += [(a, b, "green") for a, b in zip(tail, tail[1:])]
                expected = [{"labels": f'{{color="{color}",source="{a}",target="{b}"}}', "value": 60}
                            for a,b,color in edges]
                tests.append({"interval": "1m", "input_series": inputs, "promql_expr_test": [
                    {"expr": f"max by(source,target,color) ({graph})", "eval_time": "1m", "exp_samples": expected},
                    {"expr": graph, "eval_time": "75s", "exp_samples": []},
                    {"expr": status, "eval_time": "75s", "exp_samples": [
                        {"labels": '{status="No active readout"}', "value": 0}]}]})
    return {"rule_files": [], "tests": tests}


if __name__ == "__main__":
    print(yaml.safe_dump(fixtures()))
