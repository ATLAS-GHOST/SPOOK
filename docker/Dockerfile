FROM alpine:3.23.3
LABEL org.a-ghost.component=spook
ENV SPOOK_OTLP_LISTEN_ENDPOINT=0.0.0.0:4318

ARG TARGETARCH
ARG PROMETHEUS_VERSION=3.5.1
ARG GRAFANA_VERSION=12.3.3
ARG GRAFANA_BUILD=21957728731
ARG OTELCOL_VERSION=0.147.0

RUN case "${TARGETARCH}" in \
        amd64) export SPOOK_ARCH=amd64 ;; \
        arm64) export SPOOK_ARCH=arm64 ;; \
        *) echo "Unsupported TARGETARCH=${TARGETARCH}" >&2; exit 1 ;; \
    esac && \
    wget "https://github.com/prometheus/prometheus/releases/download/v${PROMETHEUS_VERSION}/prometheus-${PROMETHEUS_VERSION}.linux-${SPOOK_ARCH}.tar.gz" && \
    tar xvfz "prometheus-${PROMETHEUS_VERSION}.linux-${SPOOK_ARCH}.tar.gz" && \
    mv "prometheus-${PROMETHEUS_VERSION}.linux-${SPOOK_ARCH}" /opt/prometheus && \
    rm "prometheus-${PROMETHEUS_VERSION}.linux-${SPOOK_ARCH}.tar.gz" && \
    /opt/prometheus/prometheus --version

RUN case "${TARGETARCH}" in \
        amd64) export SPOOK_ARCH=amd64 ;; \
        arm64) export SPOOK_ARCH=arm64 ;; \
        *) echo "Unsupported TARGETARCH=${TARGETARCH}" >&2; exit 1 ;; \
    esac && \
    wget "https://dl.grafana.com/grafana/release/${GRAFANA_VERSION}/grafana_${GRAFANA_VERSION}_${GRAFANA_BUILD}_linux_${SPOOK_ARCH}.tar.gz" && \
    tar -zxvf "grafana_${GRAFANA_VERSION}_${GRAFANA_BUILD}_linux_${SPOOK_ARCH}.tar.gz" && \
    mv "grafana-${GRAFANA_VERSION}" /opt/grafana && \
    rm "grafana_${GRAFANA_VERSION}_${GRAFANA_BUILD}_linux_${SPOOK_ARCH}.tar.gz" && \
    /opt/grafana/bin/grafana-server -v

RUN case "${TARGETARCH}" in \
        amd64) export SPOOK_ARCH=amd64 ;; \
        arm64) export SPOOK_ARCH=arm64 ;; \
        *) echo "Unsupported TARGETARCH=${TARGETARCH}" >&2; exit 1 ;; \
    esac && \
    wget "https://github.com/open-telemetry/opentelemetry-collector-releases/releases/download/v${OTELCOL_VERSION}/otelcol-contrib_${OTELCOL_VERSION}_linux_${SPOOK_ARCH}.tar.gz" && \
    tar -xvf "otelcol-contrib_${OTELCOL_VERSION}_linux_${SPOOK_ARCH}.tar.gz" && \
    mv otelcol-contrib /opt/otelcol && \
    rm "otelcol-contrib_${OTELCOL_VERSION}_linux_${SPOOK_ARCH}.tar.gz" && \
    /opt/otelcol --version

RUN mkdir -p /etc/prometheus

COPY prometheus.yml /etc/prometheus/prometheus.yml

RUN mkdir -p /opt/grafana/conf/provisioning/datasources
COPY datasources.yml /opt/grafana/conf/provisioning/datasources/prometheus.yml

RUN mkdir -p /opt/grafana/conf/provisioning/dashboards
COPY dashboards.yml /opt/grafana/conf/provisioning/dashboards/dashboards.yml
RUN mkdir -p /usr/share/spook/dashboards /var/lib/grafana/dashboards
COPY dashboard.json tx_worker_dashboard.json /usr/share/spook/dashboards/

COPY otel-collector-config.yaml /etc/otel/config.yaml
COPY service-dashboards/ /usr/share/spook/services/
COPY service-providers.yml /opt/grafana/conf/provisioning/dashboards/services.yml


COPY entrypoint.sh /entrypoint.sh
RUN chmod +x /entrypoint.sh

ENTRYPOINT ["/entrypoint.sh"]
CMD ["/opt/grafana/bin/grafana-server", "--homepath=/opt/grafana", "--config=/opt/grafana/conf/defaults.ini", "web"]
