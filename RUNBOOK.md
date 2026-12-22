# Runbook — exact commands for every required screenshot

Do these in order on your laptop (Docker Desktop installed, Kubernetes
enabled in Docker Desktop settings if you use it for Section C).

## A. Containers running (Section A screenshot)

```bash
cd FA23-BSE-181
docker compose up -d --build
docker compose ps
```
Screenshot: the `docker compose ps` output showing frontend, backend and
db all `Up` / `(healthy)`. Then open http://localhost:8080 and screenshot
the app. Add a task, run `docker compose down`, then
`docker compose up -d` again — your task is still there (volume proof).

## B. Pipeline run (Section B screenshot)

1. Create a GitHub repo (e.g. `taskflow-devops`) and push this folder:
   ```bash
   git init && git add . && git commit -m "TaskFlow cloud-native DevOps project"
   git branch -M main
   git remote add origin https://github.com/taha-qazi/taskflow-devops.git
   git push -u origin main
   ```
2. GitHub → repo → **Actions** tab → open the **CI/CD Pipeline** run.
3. Screenshot it with all jobs green: Build & Test, Docker Build & Push,
   Deploy to Kubernetes, Selenium Tests.
4. After the first push, make the 3 GHCR packages public
   (GitHub → Packages → each package → Package settings → Change visibility)
   so Kubernetes can pull them without credentials.

### Docker Hub (optional but asked in Section C)
Create a Docker Hub account, then in the repo add secrets
**Settings → Secrets and variables → Actions**:
`DOCKERHUB_USERNAME` and `DOCKERHUB_TOKEN` (Docker Hub → Account
Settings → Personal access tokens). Push again — images now also go to
`docker.io/<username>/taskflow-frontend` etc. To deploy those in
Kubernetes, replace the image prefix:
```bash
sed -i 's|ghcr.io/taha-qazi|docker.io/<username>|g' k8s/*.yaml
```

## C. Kubernetes (Section C screenshots)

```bash
kubectl apply -f k8s/namespace.yaml
kubectl apply -f k8s/
kubectl -n taskflow get pods      # screenshot: all pods Running
kubectl -n taskflow get svc       # screenshot: services, frontend NodePort 30080
```
Find your local IP (`ipconfig` on Windows / `ip a` on Linux), then open
`http://<local-IP>:30080` in the browser and screenshot the running app.
The green header line "Backend: ok · Database: connected" is the proof of
frontend → backend → database connectivity.

No local cluster? The pipeline's **Deploy to Kubernetes** job already does
this on a kind cluster and prints `kubectl get pods` / `get svc` in its
log — screenshot that log as backup evidence.

## D. Selenium (Section D screenshot)

With the Compose stack up:
```bash
pip install -r selenium-tests/requirements.txt
BASE_URL=http://localhost:8080 python -m unittest discover -s selenium-tests -v
```
Screenshot the terminal showing `Ran 6 tests ... OK`.
Test screenshots are saved in `selenium-tests/screenshots/`
(and uploaded as an artifact by the pipeline).

## Insert screenshots into the report
The report has marked placeholders like
`[ INSERT SCREENSHOT: docker compose ps ]` — replace each with your
screenshot, re-export PDF, then re-zip the folder as `FA23-BSE-181.zip`.
