# SPOOK

SPOOK packages Grafana, Prometheus and the OpenTelemetry Collector. No readout
checkout is needed. With Docker, Python 3 and PyYAML installed:

```bash
bash build.sh
docker run -d --name aghost-spook --network host --restart unless-stopped \
  -v /proc:/hostfs/proc:ro -v /sys:/hostfs/sys:ro \
  -v aghost-spook-prometheus:/opt/prometheus/data \
  -v aghost-spook-grafana:/opt/grafana/data \
  --env GF_SECURITY_ADMIN_PASSWORD aghost-spook:local
```

Export a Grafana admin password before first start. Restrict network access to trusted hosts.
Open Grafana on port 3000, send OTLP/HTTP to port 4318 at `/v1/metrics`, and inspect
Prometheus targets on port 9090. Stop with `docker stop aghost-spook`.
Do not start the standalone launcher and infrastructure Compose on the same ports.

Edit [service dashboards](services/dashboards) and rebuild. PTP and IPbus scrape
loopback ports 9471 and 9472. Exporter down is distinct from board disconnected.
The SPOOK page shows process CPU/memory, ingestion, target health and active series.
Mount project-specific collector config at `/etc/otel/config.yaml`.

PRs build and test native ARM64 and AMD64 images. To publish, run **Build and
publish SPOOK** on the default branch with **publish** enabled. Configure Actions
variable `REGISTRY_USER` and secret `REGISTRY_PASSWORD` in this repository or its
`harbor` environment. The default project is `atlas-ngt-wp21` (override with
`REGISTRY_PROJECT`). Deploy `registry.cern.ch/atlas-ngt-wp21/aghost-spook:arm64`
on IGX or `:amd64` on x86.
## Readout monitoring

The Services / A-GHOST Readout dashboard (`/d/aghost-readout`) consumes OTLP
pushes on port 4318. No readout scrape port or additional target is required.
The heartbeat legend identifies the mode (loopback or rx_fpga), backend,
inference setting, DAQIRI version and source revisions. Samples older than
ten seconds disappear from the live view. No data means no recent telemetry,
not zero packet loss. Last RX age is sampled at the readout telemetry cadence.

Open **Services / A-GHOST Readout Path** (`/d/aghost-readout-path`) for the
current IGX payload path. Readout and SPOOK must both include the topology
update. Green links indicate measured stage activity; gray links are configured
but idle. Dashed blue denotes CPU queue control. Rates are per stage, not
independent measurements of every cable or memory copy. Model batch is the
configured leading input dimension, not the DAQIRI burst size. The score-file
branch indicates capture is enabled, not that a disk write was verified.

To add a mode, add its heartbeat worker name and edges under `paths` in
[`readout-path.yml`](services/dashboards/readout-path.yml), extend the graph
fixtures, and rebuild SPOOK. Templates are shipped inside the image.
