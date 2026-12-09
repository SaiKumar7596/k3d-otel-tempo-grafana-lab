# OpenTelemetry, Grafana Tempo & Grafana – Distributed Tracing Lab

## 1. Project Overview

This project demonstrates an end-to-end distributed tracing implementation using **OpenTelemetry, OpenTelemetry Collector, Grafana Tempo, and Grafana**.

The objective is to understand how application requests can be instrumented, how telemetry data is collected and processed, how distributed traces are stored, and how engineers can visualize and investigate application behavior using Grafana.

A Python FastAPI application generates telemetry data using OpenTelemetry instrumentation. The telemetry is exported to an OpenTelemetry Collector deployed inside a Kubernetes cluster. The Collector processes the traces and forwards them to Grafana Tempo for storage. Grafana connects to Tempo and provides a visual interface for searching and analyzing traces.

The application runs in GitHub Codespaces, while the observability components run inside a local K3d Kubernetes cluster.

### What this project demonstrates

- Instrumenting a Python application using OpenTelemetry.
- Generating automatic HTTP spans and custom application spans.
- Configuring an OpenTelemetry Collector to receive and process traces.
- Exporting telemetry data from the Collector to Grafana Tempo.
- Storing traces in Tempo using local storage.
- Integrating Grafana with Tempo as a trace data source.
- Searching and analyzing traces using TraceQL.
- Understanding parent-child span relationships and request execution duration.

---

## 2. Architecture

The following architecture represents the complete telemetry flow implemented in this project.

```mermaid
flowchart TD
    A["Python FastAPI Application<br/>GitHub Codespaces"]
    B["OpenTelemetry SDK<br/>Instrumentation and Spans"]
    C["OTLP gRPC Export<br/>localhost:4317"]
    D["Kubernetes Port Forwarding"]
    E["OpenTelemetry Collector<br/>K3d - monitoring namespace"]
    F["Memory Limiter and Batch Processor"]
    G["OTLP Exporter"]
    H["Grafana Tempo<br/>Trace Storage"]
    I["Grafana<br/>Visualization and TraceQL"]

    A --> B
    B --> C
    C --> D
    D --> E
    E --> F
    F --> G
    G --> H
    H --> I
```

### Architecture flow

**1. Python FastAPI Application**

A Python application exposes multiple HTTP endpoints such as `/`, `/hello`, `/orders/{order_id}`, and `/health`.

When a user sends a request, the application generates telemetry data.

**2. OpenTelemetry SDK**

OpenTelemetry instrumentation captures incoming HTTP requests and creates spans.

Custom spans are also created inside application logic to represent individual operations.

**3. OTLP Export**

The OpenTelemetry SDK exports the generated spans using the OTLP gRPC protocol through port `4317`.

**4. Kubernetes Port Forwarding**

Since the Python application runs outside the Kubernetes cluster, port forwarding connects the application's local port `4317` to the OpenTelemetry Collector service inside K3d.

**5. OpenTelemetry Collector**

The Collector receives the OTLP traces and processes them through configured processors.

The memory limiter helps control memory consumption, while the batch processor groups telemetry data before exporting it.

**6. Grafana Tempo**

The Collector forwards the processed traces to Tempo using OTLP gRPC.

Tempo stores the traces and makes them available for querying.

**7. Grafana**

Grafana uses Tempo as its data source.

Engineers can search for traces, inspect span details, analyze execution duration, and understand how individual operations are related.

---

## 3. Technologies Used

| Technology | Purpose |
|---|---|
| Python | Application development |
| FastAPI | REST API framework |
| OpenTelemetry SDK | Application instrumentation and trace generation |
| OpenTelemetry Collector | Receives, processes, and exports telemetry |
| Grafana Tempo | Distributed trace storage and querying |
| Grafana | Trace visualization and analysis |
| Kubernetes | Container orchestration |
| K3d | Lightweight Kubernetes cluster |
| Helm | Kubernetes application deployment |
| GitHub Codespaces | Development environment |
| OTLP gRPC | Telemetry transport protocol |
| TraceQL | Trace querying language |

---

## 4. Project Structure

```text
k3d-otel-tempo-grafana-lab/
│
├── app/
│   ├── app.py
│   └── requirements.txt
│
├── otel-values.yaml
├── tempo-values.yaml
├── grafana-values.yaml
│
└── README.md
```

<img width="975" height="443" alt="image" src="https://github.com/user-attachments/assets/54d3610d-cc58-47dd-88e2-ad610dd66d4e" />


### File descriptions

| File | Description |
|---|---|
| `app/app.py` | FastAPI application with OpenTelemetry instrumentation and custom spans. |
| `app/requirements.txt` | Python dependencies required to run the application. |
| `otel-values.yaml` | Helm configuration for deploying the OpenTelemetry Collector. |
| `tempo-values.yaml` | Helm configuration for deploying Grafana Tempo. |
| `grafana-values.yaml` | Helm configuration for deploying Grafana and configuring the Tempo data source. |
| `README.md` | Project documentation and implementation guide. |

---

## 5. Kubernetes Environment Setup

### Prerequisites

Ensure the following tools are available in your development environment:

- Docker
- K3d
- kubectl
- Helm
- Python 3
- Git

This implementation uses GitHub Codespaces as the development environment.

### Step 1: Install and Create the K3d cluster


Install K3d using the official installation script:

```bash
curl -s https://raw.githubusercontent.com/k3d-io/k3d/main/install.sh | bash
```

Verify the installation:

```bash
k3d version
```

Create a lightweight Kubernetes cluster with one server node and no additional agent nodes.

```bash
k3d cluster create ai-devops-lab \
  --servers 1 \
  --agents 0 \
  --k3s-arg "--disable=traefik@server:0"
```
**Command explanation:**

- `--servers 1`: Creates one Kubernetes server node.
- `--agents 0`: Does not create additional worker nodes.
- `--disable=traefik@server:0`: Disables the default Traefik ingress controller on the server node.

Verify the cluster:

```bash
kubectl get nodes
```

Check the Kubernetes system pods:

```bash
kubectl get pods -A
```

### Step 2: Create the monitoring namespace

All observability components are deployed inside a dedicated namespace called `monitoring`.

```bash
kubectl create namespace monitoring
```

Verify:

```bash
kubectl get namespaces
```

<img width="975" height="178" alt="image" src="https://github.com/user-attachments/assets/537cc691-866b-46e1-8f89-0425d2ee1537" />



### Step 3: Add Helm repositories

Add the OpenTelemetry and Grafana Helm repositories.

```bash
helm repo add open-telemetry https://open-telemetry.github.io/opentelemetry-helm-charts
```

```bash
helm repo add grafana-community https://grafana-community.github.io/helm-charts
```

Update the repositories:

```bash
helm repo update
```

<img width="975" height="233" alt="image" src="https://github.com/user-attachments/assets/6a6cdddd-8156-48d3-90a1-e7c0b45ef851" />


Verify the available charts:

```bash
helm search repo open-telemetry
helm search repo grafana-community
```


<img width="975" height="205" alt="image" src="https://github.com/user-attachments/assets/1814309e-fb76-44d4-9f1f-1bf63c916cc9" />



### Step 4: Install the ServiceMonitor CRD

The Tempo Helm configuration enables the ServiceMonitor resource.

Install its Kubernetes CustomResourceDefinition:

```bash
kubectl apply -f https://raw.githubusercontent.com/prometheus-operator/prometheus-operator/main/example/prometheus-operator-crd/monitoring.coreos.com_servicemonitors.yaml
```

Wait until the CRD is established:

```bash
kubectl wait --for condition=Established --timeout=120s crd/servicemonitors.monitoring.coreos.com
```

**Note:** This project does not deploy Prometheus or the Prometheus Operator. Installing the CRD allows the ServiceMonitor resource to be created, but does not provide an active Prometheus scraper.

---

## 6. OpenTelemetry Collector Configuration

The OpenTelemetry Collector acts as the central telemetry collection and processing component.

It is deployed as a Kubernetes Deployment with one replica.

Configuration is maintained in `otel-values.yaml`.

### Important configuration details

**Deployment mode**

```yaml
mode: deployment
replicaCount: 1
```

The Collector runs as a single Kubernetes Deployment replica.

**Image configuration**

```yaml
image:
  repository: otel/opentelemetry-collector

command:
  name: otelcol
```

The core OpenTelemetry Collector image is used.

**OTLP receivers**

```yaml
receivers:
  otlp:
    protocols:
      grpc:
        endpoint: 0.0.0.0:4317
      http:
        endpoint: 0.0.0.0:4318
```

The Collector accepts telemetry through:

- Port `4317` – OTLP gRPC.
- Port `4318` – OTLP HTTP.

**Processors**

```yaml
processors:
  memory_limiter:
    check_interval: 1s
    limit_mib: 96
    spike_limit_mib: 24

  batch:
    timeout: 5s
    send_batch_size: 512
```

The memory limiter helps prevent excessive memory consumption.

The batch processor groups telemetry data before exporting it, reducing the overhead of sending individual requests.

**Tempo exporter**

```yaml
exporters:
  otlp/tempo:
    endpoint: tempo.monitoring.svc.cluster.local:4317
    tls:
      insecure: true
```

The Collector forwards traces to the Tempo Kubernetes service through OTLP gRPC.

**Trace pipeline**

The trace pipeline connects the receiver, processors, and exporters.

```yaml
service:
  pipelines:
    traces:
      receivers: [otlp]
      processors: [memory_limiter, batch]
      exporters: [otlp/tempo, debug]
```

The pipeline performs the following operations:

1. Receives traces through OTLP.
2. Applies memory limiting.
3. Batches the telemetry data.
4. Exports traces to Tempo.
5. Sends trace information to the debug exporter for inspection in Collector logs.

---

## 7. Grafana Tempo Configuration

Grafana Tempo is responsible for storing and making distributed traces available for querying.

Its configuration is maintained in `tempo-values.yaml`.

### Important configuration details

**Single replica**

```yaml
replicas: 1
```

A single Tempo instance is deployed for this lab.

**Persistence**

```yaml
persistence:
  enabled: false
```

Persistent storage is disabled to keep the lab lightweight.

**Trace retention**

```yaml
tempo:
  retention: 1h
```

Trace retention is configured for one hour.

**OTLP receivers**

Tempo accepts traces through both OTLP gRPC and HTTP.

```yaml
tempo:
  receivers:
    otlp:
      protocols:
        grpc:
          endpoint: "0.0.0.0:4317"
        http:
          endpoint: "0.0.0.0:4318"
```

**Tempo Query**

```yaml
tempoQuery:
  enabled: true
  service:
    port: 16686
```

Tempo Query is enabled for querying and interacting with trace data.

**ServiceMonitor**

```yaml
serviceMonitor:
  enabled: true
```

This enables creation of a ServiceMonitor resource for Tempo.

**Important:** Because persistent storage is disabled, trace data is not guaranteed to survive pod replacement or cluster recreation. This configuration is intended for learning and testing, not production use.

---

## 8. Grafana Configuration

Grafana provides the user interface for searching and visualizing traces.

Configuration is maintained in `grafana-values.yaml`.

### Important configuration details

**Admin credentials**

```yaml
adminUser: admin
adminPassword: admin123
```

These credentials are configured for this local learning environment.

**Persistence**

```yaml
persistence:
  enabled: false
```

Persistent storage is disabled.

**Tempo data source**

```yaml
datasources:
  datasources.yaml:
    apiVersion: 1
    datasources:
      - name: Tempo
        type: tempo
        access: proxy
        url: http://tempo.monitoring.svc.cluster.local:3200
        isDefault: true
        editable: true
```

This automatically configures Tempo as Grafana's default data source.

The URL uses the Kubernetes internal service DNS name.

**Service configuration**

```yaml
service:
  type: ClusterIP
  port: 80
```

Grafana is exposed internally through a Kubernetes ClusterIP service and accessed externally through port forwarding.

**Security note:** The credentials above are suitable only for this isolated learning lab. Do not use default credentials or commit real passwords to GitHub in production projects.

---

## 9. Deploy the Observability Components

Deploy the components using Helm.

### Step 1: Deploy Grafana Tempo

```bash
helm upgrade --install tempo grafana-community/tempo \
  --namespace monitoring \
  --values tempo-values.yaml \
  --wait --timeout 5m
```

### Step 2: Deploy OpenTelemetry Collector

```bash
helm upgrade --install otel-collector open-telemetry/opentelemetry-collector \
  --namespace monitoring \
  --values otel-values.yaml \
  --wait --timeout 5m
```

### Step 3: Deploy Grafana

```bash
helm upgrade --install grafana grafana-community/grafana \
  --namespace monitoring \
  --values grafana-values.yaml \
  --wait --timeout 5m
```

### Step 4: Verify Kubernetes pods

```bash
kubectl get pods -n monitoring
```

<img width="975" height="246" alt="image" src="https://github.com/user-attachments/assets/0223019a-cb9c-4065-b731-45695ea094bc" />


```

Tempo runs with two containers in its pod in this deployment, so its readiness output is `2/2`.

### Step 5: Verify services

```bash
kubectl get svc -n monitoring
```

<img width="975" height="246" alt="image" src="https://github.com/user-attachments/assets/1ba1b00a-0126-467f-913c-cb000953bb93" />



Important services:

| Service | Port | Purpose |
|---|---:|---|
| grafana | 80 | Grafana web interface |
| otel-collector | 4317 | OTLP gRPC receiver |
| otel-collector | 4318 | OTLP HTTP receiver |
| tempo | 3200 | Tempo query/API endpoint |
| tempo | 4317 | OTLP gRPC receiver |
| tempo | 4318 | OTLP HTTP receiver |

Verify Helm releases:

```bash
helm list -n monitoring
```

---

## 10. Access Grafana

Grafana is deployed as a ClusterIP service, so port forwarding is used to access it from GitHub Codespaces.

Run:

```bash
kubectl port-forward -n monitoring svc/grafana 3000:80
```

<img width="975" height="155" alt="image" src="https://github.com/user-attachments/assets/2ecfb922-7cf8-413f-8ba6-e6cd1871211c" />


Keep the terminal running.

Open the **Ports** tab in GitHub Codespaces and access port `3000` in your browser.

### Grafana login

```text
Username: admin
Password: admin123
```

<img width="975" height="464" alt="image" src="https://github.com/user-attachments/assets/6d40f44f-7842-4710-a9c9-fc4485423ea1" />


### Verify the Tempo data source

Navigate to:

**Connections → Data sources → Tempo**

Verify the configured URL:

```text
http://tempo.monitoring.svc.cluster.local:3200
```

<img width="975" height="463" alt="image" src="https://github.com/user-attachments/assets/7afc82fa-0dc2-41f4-bd1d-3b9a09e05c98" />


Click **Save & test** to verify the connection.

---

<img width="975" height="169" alt="image" src="https://github.com/user-attachments/assets/890fc30d-41fc-4e60-9299-b2e60e6ed84e" />


## 11. Python Application with OpenTelemetry Instrumentation

The application is developed using FastAPI and instrumented using the OpenTelemetry Python SDK.

It runs directly inside GitHub Codespaces rather than as a Kubernetes Deployment.

### Application endpoints

| Endpoint | Purpose |
|---|---|
| `/` | Returns the application welcome message |
| `/hello` | Executes sample business logic |
| `/orders/{order_id}` | Simulates order processing |
| `/health` | Returns application health status |

### Automatic instrumentation

The FastAPI instrumentation automatically generates HTTP server spans for incoming requests.

The application also creates custom spans to represent internal operations.

For example, the order endpoint creates the following span hierarchy:

```text
GET /orders/{order_id}
       |
       └── process-order
              |
              ├── validate-order
              |
              └── fetch-order-details
```

This helps engineers understand how much time an individual operation takes within an incoming request.

### OpenTelemetry SDK configuration

The application configures:

- A TracerProvider.
- Application resource attributes.
- An OTLP gRPC span exporter.
- A BatchSpanProcessor.
- FastAPI automatic instrumentation.
- Custom spans for application operations.

The service is identified using:

```python
resource = Resource.create({
    "service.name": "python-demo-api",
    "service.version": "1.0.0",
    "deployment.environment": "k3d-lab",
})
```

The OTLP exporter sends telemetry to:

```python
otlp_exporter = OTLPSpanExporter(
    endpoint="http://localhost:4317",
    insecure=True
)
```

The BatchSpanProcessor groups spans before exporting them.

---

## 12. Run the Python Application

Navigate to the project directory:

```bash
cd /workspaces/k3d-otel-tempo-grafana-lab
```

Create a Python virtual environment:

```bash
python -m venv .venv
```

Activate the environment:

```bash
source .venv/bin/activate
```

Install the dependencies:

```bash
pip install -r app/requirements.txt
```

<img width="975" height="408" alt="image" src="https://github.com/user-attachments/assets/ea342da3-2bee-4d03-9daa-34580e7ba30c" />


### Start the Collector port forwarding

The Python application runs outside Kubernetes. Port forwarding connects its local OTLP endpoint to the Collector service.

Run it in the background:

```bash
nohup kubectl port-forward --address 127.0.0.1 \
  -n monitoring svc/otel-collector 4317:4317 \
  > /tmp/otel-port-forward.log 2>&1 < /dev/null &
```

<img width="975" height="446" alt="image" src="https://github.com/user-attachments/assets/bd37e8e3-8948-4566-8835-ca56aae91d18" />


Verify the port forwarding:

```bash
cat /tmp/otel-port-forward.log
```

Expected output:

```text
Forwarding from 127.0.0.1:4317 -> 4317
```

### Start the FastAPI application

Run the application in the background:

```bash
nohup .venv/bin/python -m uvicorn app.app:app \
  --host 0.0.0.0 --port 8000 \
  > /tmp/otel-python-app.log 2>&1 < /dev/null &
```

Verify the application logs:

```bash
cat /tmp/otel-python-app.log
```

Expected output:

```text
Uvicorn running on http://0.0.0.0:8000
```

Check the health endpoint:

```bash
curl http://localhost:8000/health
```

Expected response:

```json
{
  "status": "healthy"
}
```

---

## 13. Generate Sample Traces

Once the application and Collector port forwarding are running, send requests to the application.

Execute:

```bash
for endpoint in / /hello /orders/101 /orders/102 /health; do
  echo "Testing $endpoint"
  curl -sS "http://localhost:8000$endpoint"
  echo
done
```

This generates five sample HTTP requests.

The OpenTelemetry instrumentation creates HTTP server spans for these requests.

The custom application logic generates additional spans for `/hello` and `/orders/{order_id}`.

Wait a few seconds for the BatchSpanProcessor to export the telemetry.

### Verify Collector logs

```bash
kubectl logs -n monitoring deployment/otel-collector --since=2m
```

<img width="975" height="446" alt="image" src="https://github.com/user-attachments/assets/f86e8147-12be-4204-ad26-52c39d43fc56" />


The Collector debug exporter should show trace data being processed.

---

## 14. View and Analyze Traces in Grafana

Open Grafana and navigate to:

**Explore → Tempo**

Select the TraceQL query option.

Use the following query to search for traces belonging to the Python application:

```text
{ resource.service.name = "python-demo-api" }
```

Execute the query.

Grafana should display the traces generated by the Python application.

<img width="975" height="462" alt="image" src="https://github.com/user-attachments/assets/1cc55aee-b021-43db-afd7-20fc6ec38686" />



### What to verify

**1. Service name**

Verify that the service is displayed as:

```text
python-demo-api
```

**2. HTTP requests**

Verify that the traces include requests such as:

```text
GET /
GET /hello
GET /orders/{order_id}
GET /health
```

**3. Trace duration**

Inspect the duration of each request.

For example, the `/orders/{order_id}` endpoint takes longer because it executes multiple operations with simulated processing delays.

**4. Span hierarchy**

Open an order trace and inspect the parent-child relationship:

```text
GET /orders/{order_id}
       |
       └── process-order
              |
              ├── validate-order
              └── fetch-order-details
```

**5. Span attributes**

Inspect the attributes associated with the spans, including:

- Service name.
- HTTP method and route.
- Order ID.
- Operation name.
- Span duration.

<img width="975" height="442" alt="image" src="https://github.com/user-attachments/assets/bd41f39c-a79a-4d2e-8093-30eb4669f2f2" />



This demonstrates how distributed tracing helps identify which operations contribute to application response time.


---

## 15. Troubleshooting

The following are common issues encountered or relevant to this lab.

### Issue 1: Collector port forwarding stops

**Possible reason:** The port-forward process exits or loses its connection to the Collector pod.

**Solution:**

Check the pod:

```bash
kubectl get pods -n monitoring
```

Restart port forwarding:

```bash
nohup kubectl port-forward --address 127.0.0.1 \
  -n monitoring svc/otel-collector 4317:4317 \
  > /tmp/otel-port-forward.log 2>&1 < /dev/null &
```

Check the logs:

```bash
cat /tmp/otel-port-forward.log
```

### Issue 2: Python application is not responding

Check application logs:

```bash
cat /tmp/otel-python-app.log
```

Check the application endpoint:

```bash
curl http://localhost:8000/health
```

Restart the application if necessary.

### Issue 3: No traces appear in Grafana

Check the following:

1. Python application is running.
2. Collector port forwarding is active.
3. OpenTelemetry Collector pod is running.
4. Collector logs show trace export activity.
5. Tempo pod is running.
6. Grafana Tempo data source is configured correctly.
7. The TraceQL query uses the correct service name.

Useful commands:

```bash
kubectl get pods -n monitoring
```

```bash
kubectl logs -n monitoring deployment/otel-collector --since=5m
```

```bash
kubectl logs -n monitoring statefulset/tempo --since=5m
```

Grafana port forwarding must also remain active while accessing Grafana in the browser.

---

## 16. What We Achieved

This project successfully implements an end-to-end distributed tracing pipeline.

The following outcomes were verified:

| Component | Achievement |
|---|---|
| FastAPI | Application successfully started and served HTTP requests. |
| OpenTelemetry SDK | Generated automatic HTTP spans and custom application spans. |
| OpenTelemetry Collector | Successfully deployed and configured to receive and export traces. |
| OTLP gRPC | Application telemetry successfully reached the Collector through port forwarding. |
| Grafana Tempo | Successfully deployed to receive and store trace data. |
| Grafana | Successfully connected to Tempo as its trace data source. |
| TraceQL | Successfully queried traces using the Python service name. |
| Span visualization | Successfully viewed HTTP requests, execution durations, and nested spans. |

### Verified trace results

The following requests were successfully visible in Grafana:

| Request | Observed duration |
|---|---:|
| `GET /health` | Less than 1 ms |
| `GET /orders/{order_id}` | Approximately 151 ms |
| `GET /orders/{order_id}` | Approximately 152 ms |
| `GET /hello` | Approximately 101 ms |
| `GET /` | Approximately 1 ms |

The observed durations are from the lab execution and may vary between runs.

### Key learning outcomes

Through this implementation, we gained practical understanding of:

- How OpenTelemetry instruments an application.
- How traces and spans are generated.
- How an OpenTelemetry Collector receives and processes telemetry.
- How OTLP gRPC transfers telemetry between components.
- How Grafana Tempo stores distributed traces.
- How Grafana visualizes traces through a configured data source.
- How TraceQL can be used to search for application traces.
- How parent-child spans help understand application execution flow.

---

## 17. Architecture Limitations and Production Considerations

This project is designed as a lightweight learning lab, not a production-ready observability platform.

Some important considerations:

- **Single replica:** The Collector and Tempo configurations use a single instance for this lab.
- **No persistent storage:** Tempo and Grafana persistence are disabled. Data can be lost when their pods are replaced.
- **Local port forwarding:** The Python application reaches the Collector through a local port-forward connection. A production environment should use an appropriate network-accessible Collector endpoint.
- **No authentication between telemetry components:** OTLP communication is configured without TLS for this isolated lab.
- **No Prometheus deployment:** Metrics collection and Prometheus-based alerting are not part of this project.
- **No Loki deployment:** Log aggregation is outside this project's scope.
- **ServiceMonitor:** The Tempo ServiceMonitor resource is enabled, but no Prometheus scraper is installed to consume it.

For production use, consider persistent storage, high availability, resource sizing, secure OTLP communication, authentication, access controls, monitoring, and retention policies.

---

## 18. Cleanup

To remove the Helm releases:

```bash
helm uninstall grafana -n monitoring
```

```bash
helm uninstall otel-collector -n monitoring
```

```bash
helm uninstall tempo -n monitoring
```

Delete the monitoring namespace:

```bash
kubectl delete namespace monitoring
```

Delete the K3d cluster:

```bash
k3d cluster delete otel-tempo-lab
```

---

## 19. Conclusion

This project demonstrates how distributed tracing can be implemented using OpenTelemetry, OpenTelemetry Collector, Grafana Tempo, and Grafana.

A Python application was instrumented to generate traces, the Collector received and processed the telemetry, Tempo stored the trace data, and Grafana provided a centralized interface to search and inspect the traces.

The completed implementation demonstrates the complete journey of telemetry data:

**Application → OpenTelemetry SDK → OpenTelemetry Collector → Grafana Tempo → Grafana**

This hands-on lab provides a practical foundation for understanding distributed tracing and observability in Kubernetes-based environments.
