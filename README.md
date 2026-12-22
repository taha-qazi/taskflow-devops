# TaskFlow — Cloud-Native Student Task Manager

**CSC418 DevOps for Cloud Computing · CLO-5**
**Taha Bin Yousuf · FA23-BSE-181 · COMSATS University Islamabad, Lahore Campus**

A 3-tier cloud-native application built and deployed with Docker,
Docker Compose, GitHub Actions CI/CD, Kubernetes and Selenium testing.

| Tier | Technology | Port |
|---|---|---|
| Frontend | HTML/CSS/JavaScript served by Nginx (reverse proxy `/api`) | 8080 (Compose) / 30080 (K8s NodePort) |
| Backend/API | Python Flask + Gunicorn, REST API | 5000 |
| Database | PostgreSQL 16, persisted with a volume / PVC | 5432 |

Features: add tasks (title, course, priority, due date), complete/reopen,
delete, search, status filter, live statistics, and a health endpoint
(`GET /api/health`) that proves backend → database connectivity.

## Run with Docker Compose (Section A)

```bash
docker compose up -d --build
docker compose ps            # all three containers running
# open http://localhost:8080
docker compose down          # stop (data stays in the db-data volume)
```

## CI/CD (Section B)

`.github/workflows/cicd.yml` runs on every push / pull request to `main`:

1. **Build & Test** — compiles backend, checks frontend JS, runs 6 API unit tests
2. **Docker Build & Push** — builds the 3 images, pushes to GHCR
   (and to Docker Hub automatically if `DOCKERHUB_USERNAME` /
   `DOCKERHUB_TOKEN` secrets are set)
3. **Deploy to Kubernetes** — creates a kind cluster, applies `k8s/`,
   waits for rollout, verifies frontend → backend → database with curl
4. **Selenium Tests** — starts the Compose stack, runs 6 Selenium tests,
   uploads screenshots as a build artifact

## Deploy on Kubernetes (Section C)

```bash
kubectl apply -f k8s/namespace.yaml
kubectl apply -f k8s/
kubectl -n taskflow get pods
kubectl -n taskflow get svc
# open http://<your-local-IP>:30080
```

## Selenium tests (Section D)

```bash
pip install -r selenium-tests/requirements.txt
BASE_URL=http://localhost:8080 python -m unittest discover -s selenium-tests -v
```

## Project structure

```
frontend/          Dockerfile, nginx.conf, index.html, styles.css, app.js
backend/           Dockerfile, app.py, db.py, requirements.txt, tests/
database/          Dockerfile, init.sql
docker-compose.yml 3 services, common network, persisted DB volume
k8s/               namespace, configmap, secret, db/backend/frontend manifests
.github/workflows/ cicd.yml (build, test, push, deploy, selenium)
selenium-tests/    6 automated UI tests + screenshots
report/            assignment report (PDF + DOCX)
screenshots/       output screenshots
RUNBOOK.md         exact commands for every required screenshot
VIVA-CHEAT-SHEET.md  viva questions and answers
```
