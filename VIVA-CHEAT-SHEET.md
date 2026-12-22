# Viva Cheat Sheet — TaskFlow (23 Dec 2026)

**One-line intro:** "Sir, TaskFlow is a 3-tier student task manager —
Nginx frontend, Flask REST API backend, PostgreSQL database — containerized
with Docker, orchestrated with Compose and Kubernetes, delivered through a
GitHub Actions CI/CD pipeline, and tested with Selenium."

## Architecture
- **Why 3 tiers?** Separation of concerns: UI, business logic, data can be
  scaled, deployed and replaced independently.
- **How does frontend talk to backend?** Browser calls `/api/...` on the
  frontend origin; Nginx reverse-proxies it to `backend:5000`. No CORS
  issues, and the same build works in Compose and Kubernetes because the
  service name `backend` resolves in both.
- **How does backend talk to DB?** `DATABASE_URL` env variable pointing to
  host `db` (service name = DNS name), port 5432, via psycopg2.
- **Health proof:** `GET /api/health` returns
  `{"status":"ok","database":"connected"}` — it actually runs `SELECT 1`.

## Docker (Section A)
- **Image vs container:** image is the immutable template (built from a
  Dockerfile), container is a running instance of it.
- **Why separate Dockerfile per tier?** Each tier has its own runtime and
  dependencies; smaller images, independent rebuilds.
- **Layer caching:** `requirements.txt` is copied and installed before the
  code, so code-only changes don't reinstall dependencies.
- **Compose network:** all 3 services on `taskflow-net`; they reach each
  other by service name. Only frontend/backend/db ports are published.
- **Persistence:** named volume `db-data` mounted at
  `/var/lib/postgresql/data` — data survives `docker compose down`.
- **depends_on + healthcheck:** backend waits until DB passes
  `pg_isready`; frontend waits until backend `/api/health` passes.
- **Non-root:** backend image runs as `appuser`, not root.

## CI/CD (Section B)
- **Trigger:** push and pull request on `main` (`on:` block).
- **Stages:** build+unit tests → Docker build & push to registry (GHCR,
  Docker Hub if secrets set) → deploy to Kubernetes (kind cluster, apply
  manifests, rollout status, curl verification) → Selenium tests.
- **Why push only on main, not PR?** PRs verify build/tests without
  publishing unreviewed images.
- **Secrets:** registry credentials come from GitHub secrets /
  `GITHUB_TOKEN`, never hard-coded.
- **CI vs CD:** CI = build + test on every change; CD = automatic
  deployment after tests pass.

## Kubernetes (Section C)
- **Pod:** smallest deployable unit, one or more containers sharing network.
- **Deployment:** manages replicas, rolling updates, self-healing —
  delete a pod and it is recreated.
- **Service:** stable DNS name + IP in front of pods. `db` and `backend`
  are ClusterIP (internal only); `frontend` is NodePort 30080, reachable
  at `http://<local-IP>:30080`.
- **Why 2 replicas frontend/backend, 1 for DB?** Stateless tiers scale
  horizontally; the database has one writer on its PVC (Recreate strategy).
- **ConfigMap vs Secret:** non-sensitive config vs base64-encoded
  credentials (base64 is encoding, not encryption — real clusters add
  encryption at rest / external secret managers).
- **Probes:** readiness = ready to receive traffic; liveness = restart if
  hung. Backend probes hit `/api/health`.
- **PVC:** persistent storage claim (1Gi) so DB data survives pod restarts.
- **Namespace `taskflow`:** isolates this app's resources.

## Selenium (Section D)
- **6 tests:** homepage loads + DB connected banner, add-task form,
  empty-title validation, complete-button behaviour, search filter,
  frontend→backend API response via `fetch('/api/health')`.
- **Explicit waits:** `WebDriverWait` + expected conditions instead of
  `sleep`, so tests are fast and not flaky.
- **Headless Chrome** in CI; screenshots saved per test and uploaded as
  pipeline artifacts.

## Trap questions
- *"What if the backend pod dies?"* Deployment recreates it; Service routes
  to the healthy replica meanwhile.
- *"What if DB container is removed in Compose?"* Data is in the volume,
  new container reattaches it.
- *"Difference Compose vs Kubernetes?"* Compose = single host, simple;
  K8s = cluster orchestration, scaling, self-healing, rolling updates.
- *"Why not put DB password in code?"* 12-factor: config via environment;
  secrets injected at runtime, different per environment.
- *"Image tag `latest` risk?"* Not reproducible; production should pin
  version/SHA tags. (Honest answer, shows understanding.)
