#!/bin/sh

set -e

DASHBOARD_DIR="${GRAFANA_DASHBOARDS_DIR:-/var/lib/grafana/dashboards}"
DEFAULT_DASHBOARD_DIR="/usr/share/spook/dashboards"

mkdir -p "${DASHBOARD_DIR}"

if [ -z "$(find "${DASHBOARD_DIR}" -maxdepth 1 -name '*.json' -print -quit)" ]; then
    cp "${DEFAULT_DASHBOARD_DIR}"/*.json "${DASHBOARD_DIR}"/
fi

/opt/otelcol --config /etc/otel/config.yaml &
OTEL_PID="$!"

sleep 1
if ! kill -0 "${OTEL_PID}" 2>/dev/null; then
    echo "OpenTelemetry Collector failed to start" >&2
    wait "${OTEL_PID}"
    exit 1
fi

/opt/prometheus/prometheus \
    --config.file=/etc/prometheus/prometheus.yml \
    --storage.tsdb.path=/opt/prometheus/data \
    --web.listen-address=:9090 \
    --web.enable-admin-api &


exec "$@"
