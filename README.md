# Event Manager API

A REST API for managing events, participants, and event registrations.

This project is developed with **Python** and **FastAPI** and uses **SQLite** for data persistence. It is designed as a practical software engineering project and will later be used with tools such as Git, Docker, and CI/CD.

## 1. Project Description

The **Event Manager API** allows users to:

* Create and manage events
* Register participants
* Search for events
* Manage participant information
* Register participants for events
* View participants registered for an event
* Enforce business rules related to events and registrations

The API provides an interactive Swagger interface for testing and exploring the available endpoints.

## 2. Technologies

The project uses:

* **Python**
* **FastAPI** — REST API framework
* **SQLAlchemy** — ORM for database access
* **SQLite** — relational database
* **Pydantic** — data validation
* **Uvicorn** — ASGI server
* **Pytest** — testing framework
* **HTTPX** — HTTP client used with the testing environment

## 3. Project Structure

```text
EventManager/
│
├── .gitignore
├── README.md
├── requirements.txt
│
└── app/
    ├── __init__.py
    ├── main.py
    ├── database.py
    ├── models.py
    ├── schemas.py
    │
    └── routers/
        ├── __init__.py
        ├── events.py
        ├── participants.py
        └── registrations.py
```

### Main components

**`app/main.py`**

Creates the FastAPI application and registers the API routers.

**`app/database.py`**

Configures the SQLite database and SQLAlchemy database sessions.

**`app/models.py`**

Defines the database models:

* Event
* Participant
* Registration

**`app/schemas.py`**

Defines the Pydantic schemas used for request validation and API responses.

**`app/routers/`**

Contains the API endpoints organized by functionality:

* Events
* Participants
* Registrations

## 4. Installation and Execution

### Prerequisites

Make sure the following are installed:

* Python 3.10 or later
* Git

### Clone the repository

```bash
git clone https://github.com/smaaliSahar/EventManager.git
cd EventManager
```

### Create a virtual environment

On Windows:

```bash
python -m venv .venv
```

Activate it:

```bash
.venv\Scripts\activate
```

On Linux/macOS:

```bash
python3 -m venv .venv
source .venv/bin/activate
```

### Install dependencies

```bash
pip install -r requirements.txt
```

### Start the application

```bash
uvicorn app.main:app --reload
```

The API will be available at:

```text
http://127.0.0.1:8000
```

## 5. API Documentation

FastAPI automatically generates interactive API documentation.

### Swagger UI

Open:

```text
http://127.0.0.1:8000/docs
```

Swagger allows you to:

* View all available endpoints
* Inspect request and response schemas
* Send HTTP requests
* Test the API interactively

### ReDoc

An alternative API documentation interface is available at:

```text
http://127.0.0.1:8000/redoc
```

## 6. API Endpoints

### Events

| Method | Endpoint              | Description            |
| ------ | --------------------- | ---------------------- |
| POST   | `/events/`            | Create an event        |
| GET    | `/events/`            | List all events        |
| GET    | `/events/?search=...` | Search events by title |
| GET    | `/events/{event_id}`  | Get an event           |
| PUT    | `/events/{event_id}`  | Update an event        |
| DELETE | `/events/{event_id}`  | Delete an event        |

### Participants

| Method | Endpoint                         | Description          |
| ------ | -------------------------------- | -------------------- |
| POST   | `/participants/`                 | Create a participant |
| GET    | `/participants/`                 | List participants    |
| GET    | `/participants/{participant_id}` | Get a participant    |
| DELETE | `/participants/{participant_id}` | Delete a participant |

### Registrations

| Method | Endpoint                                       | Description                               |
| ------ | ---------------------------------------------- | ----------------------------------------- |
| POST   | `/events/{event_id}/register/{participant_id}` | Register a participant for an event       |
| GET    | `/events/{event_id}/participants`              | List participants registered for an event |

## 7. Business Rules

The application enforces several business rules.

### Events

* An event title is required.
* An event title must contain at least 3 characters.
* An event location is required.
* The event date cannot be in the past.
* Event capacity must be greater than zero.
* Event capacity cannot exceed 10,000.

### Participants

* A participant name is required.
* A participant name must contain at least 2 characters.
* A participant must provide a valid email address.
* Each email address must be unique.

### Registrations

* The event must exist.
* The participant must exist.
* A participant cannot register for the same event more than once.
* An event cannot accept registrations after reaching its capacity.

### Database relationships

An event can have multiple registrations, and a participant can register for multiple events.

When an event or participant is deleted, its associated registrations are also removed.

## 8. Database

The application uses **SQLite**.

The database file is created automatically when the application starts:

```text
events.db
```

The database file is excluded from Git through `.gitignore`.

This means that each local installation of the application can have its own database.

## 9. Error Handling

The API returns appropriate HTTP status codes for common error situations.

Examples include:

* `201 Created` — resource successfully created
* `200 OK` — successful request
* `204 No Content` — successful deletion
* `400 Bad Request` — invalid business rule
* `404 Not Found` — requested resource does not exist
* `409 Conflict` — operation conflicts with an existing resource or business rule

## 10. Example Workflow

A typical use of the API is:

```text
Create an Event
      ↓
Create a Participant
      ↓
Register the Participant
      ↓
View Event Participants
```

The API can be explored interactively through Swagger UI:

```text
http://127.0.0.1:8000/docs
```

## 11. Kubernetes Deployment (Lab 6)

The manifests in `k8s/` deploy two backend replicas, two frontend replicas,
and a persistent SQLite volume. The backend is available inside the cluster at
`backend-service:8000`; the frontend is exposed at `http://localhost`.
The frontend proxies API requests through `/api/events/`, so the browser does
not need direct access to the internal backend service.

Apply and inspect the Kubernetes resources with:

```powershell
kubectl apply -f k8s/
kubectl get deployments,pods,services,pvc
kubectl rollout status deployment/backend-deployment
kubectl rollout status deployment/frontend-deployment
```

The frontend provides a form to create events and a list to fetch them again.
The backend's SQLite database is stored on the `sqlite-pvc` claim mounted at
`/data`.

The Lab 7 GitHub Actions workflow builds and pushes both images on `main` and
deploys Terraform modules through the separately labelled self-hosted runners
described below. The commands above remain available for manual Lab 6
deployment.

### Lab 6 Reflection

**Q1.1 — Storage and state.** A PVC requests persistent storage independently
of a pod's lifecycle. Kubernetes binds it to a PersistentVolume, so a
replacement pod can mount the same SQLite file. A Docker Compose local volume
is managed by the Docker host and is not scheduled or rebound by Kubernetes.

**Q1.2 — Service abstraction.** A `ClusterIP` service gives the backend a
stable cluster-internal address and DNS name without exposing it externally.
A `LoadBalancer` service exposes the frontend outside the cluster, at
`localhost` in this Docker Desktop setup.

**Q2.1 — Health and reliability.** A liveness probe detects a stuck or failed
container and can cause Kubernetes to restart it. A readiness probe controls
whether a pod receives service traffic. During a rolling update, an unready
replacement is not considered available, so the rollout waits instead of
sending traffic to it.

**Q3.1 — Security context.** `runAsNonRoot: true` prevents the container from
starting as root, while `runAsUser: 1000` selects a predictable unprivileged
UID. This supports least privilege and limits the impact of a compromised
process; it does not replace other container and host security controls.

**Q3.2 — Continuous deployment.** A self-hosted runner on the developer
machine can use that machine's Docker Desktop Kubernetes context and
credentials. A GitHub-hosted runner is outside the local network and cannot
normally reach the developer's local cluster.

## 12. Terraform & GitOps Deployment (Lab 7)

The Terraform root module provisions the backend, its SQLite PVC, and the
frontend in the `docker-desktop` Kubernetes context. The backend is exposed
inside its cluster at `backend-service:8000`; the frontend `LoadBalancer`
listens on `http://localhost`. For a two-laptop deployment, Laptop A runs the
backend and Laptop B runs the frontend. Set the repository variable
`API_BASE_URL` to `http://<LAPTOP_A_IP>:8000` using Laptop A's reachable LAN or
Tailscale IP. This must be configured before the frontend runner deploys.

### Install and verify tools on Windows

Install Terraform and tfsec with Chocolatey or Scoop if they are not already
installed:

```powershell
choco install terraform
choco install tfsec
# Or use: scoop install terraform; scoop install tfsec
terraform -version
tfsec --version
```

Install Docker Desktop and `kubectl`, then enable Kubernetes in Docker Desktop
Settings → Kubernetes → Enable Kubernetes. Confirm the local context:

```powershell
kubectl config current-context
kubectl cluster-info
kubectl get nodes -o wide
```

The current context must be `docker-desktop`. Keep Docker Desktop running while
Terraform or the self-hosted runner manages the cluster.

### Configure GitHub Actions

In the repository's Settings → Secrets and variables → Actions, create these
repository secrets:

* `DOCKERHUB_USERNAME` — the Docker Hub account that can push both images.
* `DOCKERHUB_TOKEN` — a Docker Hub access token (not a password).

Add the `API_BASE_URL` repository variable with Laptop A's reachable address.
Do not commit either the Docker Hub token or Terraform state.

Register one Windows self-hosted runner on each laptop from Settings → Actions
→ Runners → New self-hosted runner. Use the temporary registration token shown
by GitHub and assign the matching label:

```powershell
# Laptop A
.\config.cmd --url https://github.com/ahmedhoussemeddine/-EventManager-Pair15 --token <TEMPORARY_TOKEN> --labels self-hosted,backend-server

# Laptop B (use its own downloaded runner and temporary token)
.\config.cmd --url https://github.com/ahmedhoussemeddine/-EventManager-Pair15 --token <TEMPORARY_TOKEN> --labels self-hosted,frontend-server

.\run.cmd
```

Each runner must run as the same Windows account that has Docker Desktop
Kubernetes access. The workflow stores each laptop's Terraform state under
`%USERPROFILE%\.terraform-state`, outside the clean checkout directory, so
subsequent runs can update rather than recreate the resources.

### Run Terraform locally

Set `api_base_url` to Laptop A's IP when running the frontend from Laptop B.
Set the image variables to images already pushed to Docker Hub before planning:

```powershell
$env:TF_VAR_backend_image = "your-dockerhub-user/eventmanager-backend:latest"
$env:TF_VAR_frontend_image = "your-dockerhub-user/eventmanager-frontend:latest"
terraform init
terraform fmt -check -recursive
terraform validate
tfsec .
terraform plan -var="api_base_url=http://<LAPTOP_A_IP>:8000"
terraform apply -var="api_base_url=http://<LAPTOP_A_IP>:8000"
terraform state list
terraform state show module.backend.kubernetes_deployment.backend_deployment
```

On a push to `main`, the workflow runs formatting, validation, and tfsec,
builds and pushes immutable commit-tagged backend/frontend images, then uses
the `backend-server` and `frontend-server` runners to apply their respective
Terraform modules. Cross-laptop access also requires Laptop A's firewall to
allow inbound TCP port 8000 and both laptops to be on a mutually reachable
network. Because the backend Service is intentionally `ClusterIP`, keep this
port-forward running in a separate PowerShell window on Laptop A after the
backend deployment:

```powershell
kubectl port-forward --address 0.0.0.0 service/backend-service 8000:8000
```

This exposes the service on Laptop A's network interfaces; allow inbound TCP
8000 in Windows Firewall only for the trusted peer network.

To remove resources deployed by GitHub Actions, run the matching destroy on
each laptop so Terraform uses that laptop's persistent state:

```powershell
# Laptop A
terraform init -reconfigure -backend-config="path=$env:USERPROFILE\.terraform-state\eventmanager-backend.tfstate"
terraform destroy -auto-approve -target=module.backend

# Laptop B
terraform init -reconfigure -backend-config="path=$env:USERPROFILE\.terraform-state\eventmanager-frontend.tfstate"
terraform destroy -auto-approve -target=module.frontend
```

Verify teardown with `kubectl get pods,services,pvc`.

## 13. Enterprise PostgreSQL, Multi-Page UI, Ansible & E2E Testing (Lab 8)

### PostgreSQL Migration & Multi-Page Frontend

* `app/database.py` supports PostgreSQL via `POSTGRES_USER`, `POSTGRES_PASSWORD`, `POSTGRES_HOST`, and `POSTGRES_DB` (falling back to SQLite for isolated local/unit testing).
* `modules/postgres/` provisions `postgres-secret`, `postgres-pvc` (`1Gi` RWO), `postgres-deployment` (`postgres:15-alpine`), and `postgres-service` (`ClusterIP:5432`).
* `frontend/public/` provides the four-page web interface (`index.html`, `create-event.html`, `event-details.html`, `participants.html`).
* `docker-compose.yml` links `postgres`, `backend`, and `frontend` with persistent `postgres_data` storage.

### Ansible Configuration Management & Database Seeding

```bash
ansible-playbook -i playbooks/inventory.ini playbooks/configure_nginx.yml
ansible-playbook -i playbooks/inventory.ini playbooks/seed_database.yml
```

### Automated E2E Testing (Pytest + Selenium)

```bash
RUN_E2E=1 E2E_BASE_URL=http://localhost pytest -v -m e2e
```

### Lab 8 Reflection Answers

* **Q1 (PVC Volume Management):** The `PersistentVolumeClaim` (`postgres-pvc`) decouples storage from pod lifecycles. If the PostgreSQL pod crashes, restarts, or rolls out during CI/CD, Kubernetes re-attaches the same `PersistentVolume` to the replacement pod, preserving `/var/lib/postgresql/data`.
* **Q2 (IaC vs. Config Management):** Terraform HCL declaratively manages infrastructure state (Kubernetes Secrets, PVCs, Deployments, Services) with drift detection and lifecycle graphs, whereas Ansible handles procedural configuration management and runtime operational tasks (Nginx config, firewall rules, DB seeding).
* **Q3 (Reverse Proxy & Networking):** Serving the frontend and proxying `/events/` and `/participants/` through the same Nginx origin (`http://localhost`) keeps browser requests same-origin, eliminating cross-origin preflight failures while keeping the backend internal.
* **Q4 (Test Automation Integration):** Combining `pytest` with Selenium WebDriver validates the full browser → Nginx/gateway → FastAPI → PostgreSQL flow end-to-end across real DOM elements and HTTP requests.
* **Q5 (Operational Automation):** Ansible can rotate or update Nginx reverse-proxy rules without rebuilding images, apply host firewall rules (`ufw`), and execute idempotent database seeding or health verification tasks against running pods/hosts.

## 14. Observability & PLG Stack (Lab 9)

* FastAPI is instrumented via `prometheus-fastapi-instrumentator` exposing `/metrics`.
* `k8s/monitoring-namespace.yaml`, `k8s/postgres-exporter.yaml`, `k8s/nginx-exporter.yaml`, `k8s/prometheus-configmap.yaml`, `k8s/prometheus-deployment.yaml`, `k8s/loki-deployment.yaml`, `k8s/promtail-daemonset.yaml`, and `k8s/grafana-deployment.yaml` deploy Prometheus, Loki, Promtail, and Grafana with RED Method dashboards and `HighErrorRate` alerts.
* Load & incident simulation:

```bash
python tests/simulate_load.py --target http://localhost/events/ --rate 50 --inject-errors
```

## 15. CI/CD Pipeline Triggers

The workflow in `.github/workflows/devops-pipeline.yml` runs on every push/PR to `main`:
1. `test`: Unit & integration tests with `pytest --cov=app --cov-fail-under=85`.
2. `lint-and-sec`: `terraform fmt`, `terraform validate`, `tfsec .`, Ansible syntax checks, and Kubernetes YAML validation.
3. `e2e-selenium`: Headless Chrome Selenium E2E suite against live backend + frontend processes.
4. `build-and-push-backend` & `build-and-push-frontend`: Build and push images to Docker Hub (`ahmedlbd/eventmanager-backend` & `ahmedlbd/eventmanager-frontend`) on `main`.
5. `deploy-postgres`, `deploy-backend`, `deploy-frontend`: Self-hosted runner GitOps deployment when `ENABLE_SELF_HOSTED_DEPLOY=true` repository variable is set or triggered via `workflow_dispatch` (`deploy_to_runners: true`).

