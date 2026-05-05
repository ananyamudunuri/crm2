# Docker Deployment Guide

This guide explains how to deploy the CRM application locally with Docker Compose and how to deploy the full stack (frontend, backend, PostgreSQL) into Google Cloud Platform (GCP).

## Repository layout

- `backend/`: FastAPI backend service and `Dockerfile`
- `frontend/`: React frontend service and `Dockerfile`
- `frontend/docker-compose.yml`: local multi-service Docker Compose file that orchestrates `postgres`, `backend`, and `frontend`

## Build definitions in this repository

### Backend Dockerfile (`backend/Dockerfile`)

```dockerfile
# Multi-stage build for production optimization
FROM python:3.11-slim as builder

# Install build dependencies
RUN apt-get update && apt-get install -y \
    gcc \
    g++ \
    libpq-dev \
    && rm -rf /var/lib/apt/lists/*

# Set working directory
WORKDIR /app

# Copy requirements and install dependencies
COPY requirements.txt .
RUN pip install --user --no-cache-dir -r requirements.txt

# Final stage
FROM python:3.11-slim

# Install runtime dependencies
RUN apt-get update && apt-get install -y \
    libpq-dev \
    && rm -rf /var/lib/apt/lists/*

# Create non-root user
RUN useradd -m -u 1000 appuser

# Copy Python dependencies from builder
COPY --from=builder /root/.local /home/appuser/.local

# Set environment variables before switching user
ENV PATH="/home/appuser/.local/bin:${PATH}" \
    PYTHONPATH=/app \
    PYTHONUNBUFFERED=1

# Set working directory
WORKDIR /app

# Copy application code
COPY --chown=appuser:appuser . .

# Copy .env file if exists (optional)
COPY .env .env.production 2>/dev/null || true

# Switch to non-root user
USER appuser

# Expose port
EXPOSE 8000

# Health check
HEALTHCHECK --interval=30s --timeout=3s --start-period=5s --retries=3 \
    CMD python -c "import urllib.request; urllib.request.urlopen('http://localhost:8000/health')" || exit 1

# Run the application
CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]
```

### Frontend Dockerfile (`frontend/Dockerfile`)

```dockerfile
# Multi-stage build for React
FROM node:18-alpine as builder

WORKDIR /app

# Copy package files
COPY package*.json ./
RUN npm install --omit=dev

# Copy source code
COPY . .

# Build the app
RUN npm run build

# Production stage with nginx
FROM nginx:alpine

# Copy custom nginx config
COPY nginx.conf /etc/nginx/conf.d/default.conf

# Copy built files from builder
COPY --from=builder /app/build /usr/share/nginx/html

# Expose port
EXPOSE 80

# Health check
HEALTHCHECK --interval=30s --timeout=3s --start-period=5s --retries=3 \
    CMD wget --quiet --tries=1 --spider http://localhost/ || exit 1

CMD ["nginx", "-g", "daemon off;"]
```

### Local Docker Compose file (`frontend/docker-compose.yml`)

```yaml
version: '3.8'

services:
  postgres:
    image: postgres:14-alpine
    container_name: crm_postgres
    environment:
      POSTGRES_USER: ${POSTGRES_USER:-postgres}
      POSTGRES_PASSWORD: ${POSTGRES_PASSWORD:-postgres}
      POSTGRES_DB: ${POSTGRES_DB:-crm_db}
    ports:
      - "5432:5432"
    volumes:
      - postgres_data:/var/lib/postgresql/data
    healthcheck:
      test: ["CMD-SHELL", "pg_isready -U postgres"]
      interval: 10s
      timeout: 5s
      retries: 5
    networks:
      - crm_network

  backend:
    build: ./backend
    container_name: crm_backend
    environment:
      POSTGRES_HOST: postgres
      POSTGRES_PORT: 5432
      POSTGRES_USER: ${POSTGRES_USER:-postgres}
      POSTGRES_PASSWORD: ${POSTGRES_PASSWORD:-postgres}
      POSTGRES_DB: ${POSTGRES_DB:-crm_db}
      ENVIRONMENT: development
      DEBUG: "true"
    ports:
      - "8000:8000"
    volumes:
      - ./backend:/app
      - /app/__pycache__  # Avoid mounting Python cache
    depends_on:
      postgres:
        condition: service_healthy
    command: uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload
    networks:
      - crm_network

  frontend:
    build: ./frontend
    container_name: crm_frontend
    environment:
      REACT_APP_API_URL: http://localhost:8000/api/v1
    ports:
      - "3000:80"
    volumes:
      - ./frontend:/app
      - /app/node_modules  # Avoid mounting node_modules
    depends_on:
      - backend
    networks:
      - crm_network

volumes:
  postgres_data:
    driver: local

networks:
  crm_network:
    driver: bridge
```

## Local Docker deployment (developer/test)

### Prerequisites

- Docker Desktop installed on Windows
- Git Bash, PowerShell, or another terminal
- Project cloned at `c:\projects\crm-app`

### Step 1: Verify `frontend/docker-compose.yml`

The repository includes a Compose file at `frontend/docker-compose.yml` that defines:

- `postgres` using `postgres:14-alpine`
- `backend` built from `backend/`
- `frontend` built from `frontend/`

### Step 2: Start the services

1. Open a terminal in `c:\projects\crm-app`
2. Run:

```powershell
cd frontend
docker compose up --build
```

This command builds the backend and frontend images, creates the PostgreSQL container, and starts all services.

### Step 3: Access the app

- Frontend: `http://localhost:3000`
- Backend API: `http://localhost:8000/api/v1`
- PostgreSQL port: `localhost:5432`

### Step 4: Stop the stack

```powershell
docker compose down
```

If you want to remove volumes as well:

```powershell
docker compose down -v
```

## Build images manually

If you want to build each image manually before pushing to a registry:

### Backend image

```powershell
cd c:\projects\crm-app\backend
docker build -t gcr.io/<PROJECT_ID>/crm-backend:latest .
```

### Frontend image

```powershell
cd c:\projects\crm-app\frontend
docker build -t gcr.io/<PROJECT_ID>/crm-frontend:latest .
```

### Optional: PostgreSQL image

For production deployments on Kubernetes, it is usually better to use a managed database like Cloud SQL. If you want a containerized database, use the official image:

```powershell
docker pull postgres:14-alpine
```

## GCP deployment overview

This section shows a recommended path for deploying the full stack on GCP using Cloud Run and container images hosted in Artifact Registry or Container Registry.

### Recommended architecture

- `frontend` container on Cloud Run
- `backend` container on Cloud Run
- `postgres` using Cloud SQL for production
- Cloud Run internal/external connectivity from frontend to backend via public HTTPS endpoint

### Preconditions

- A GCP project created
- `gcloud` CLI installed and authenticated
- Cloud Run API enabled
- Artifact Registry or Container Registry enabled
- Cloud SQL Admin API enabled if using Cloud SQL

### Step 1: Set project and region

```powershell
gcloud auth login
gcloud config set project <PROJECT_ID>
gcloud config set run/region us-central1
```

### Step 2: Enable required GCP services

```powershell
gcloud services enable run.googleapis.com artifactregistry.googleapis.com sqladmin.googleapis.com
```

### Step 3: Create Artifact Registry repository

```powershell
gcloud artifacts repositories create crm-repo --repository-format=docker --location=us-central1
```

### Step 4: Build and push images to GCP

Build and push backend:

```powershell
cd c:\projects\crm-app\backend
docker build -t us-central1-docker.pkg.dev/<PROJECT_ID>/crm-repo/crm-backend:latest .
docker push us-central1-docker.pkg.dev/<PROJECT_ID>/crm-repo/crm-backend:latest
```

Build and push frontend:

```powershell
cd c:\projects\crm-app\frontend
docker build -t us-central1-docker.pkg.dev/<PROJECT_ID>/crm-repo/crm-frontend:latest .
docker push us-central1-docker.pkg.dev/<PROJECT_ID>/crm-repo/crm-frontend:latest
```

If you use Container Registry instead of Artifact Registry, replace the image names with `gcr.io/<PROJECT_ID>/...`.

### Step 5: Database strategy

#### Option A: Cloud SQL PostgreSQL (recommended)

Create a Cloud SQL PostgreSQL instance:

```powershell
gcloud sql instances create crm-db --database-version=POSTGRES_14 --tier=db-f1-micro --region=us-central1
```

Create a database and user:

```powershell
gcloud sql databases create crm_db --instance=crm-db
gcloud sql users set-password postgres --instance=crm-db --password='<STRONG_PASSWORD>'
```

Get the instance connection name:

```powershell
gcloud sql instances describe crm-db --format='value(connectionName)'
```

#### Option B: Containerized PostgreSQL for dev/testing

This is not recommended for production. Use a dedicated PostgreSQL instance if you need containerized storage, or run local Docker Compose for development instead.

### Step 6: Configure backend environment variables

Backend env vars for Cloud Run:

- `POSTGRES_HOST` -> Cloud SQL private IP or `localhost` when using the Cloud SQL Auth proxy
- `POSTGRES_PORT` -> `5432`
- `POSTGRES_USER` -> e.g. `postgres`
- `POSTGRES_PASSWORD` -> your Cloud SQL password
- `POSTGRES_DB` -> `crm_db`
- `ENVIRONMENT` -> `production`
- `DEBUG` -> `false`
- `PORT` -> `8000`

> Cloud Run sets `PORT` for container traffic. The backend service is configured to listen on port `8000`, so pass `PORT=8000` or update the command to use `--port $PORT`.

### Step 7: Deploy the backend to Cloud Run

```powershell
gcloud run deploy crm-backend \
  --image us-central1-docker.pkg.dev/<PROJECT_ID>/crm-repo/crm-backend:latest \
  --platform managed \
  --region us-central1 \
  --allow-unauthenticated \
  --set-env-vars POSTGRES_USER=postgres,POSTGRES_PASSWORD='<STRONG_PASSWORD>',POSTGRES_DB=crm_db,POSTGRES_HOST=127.0.0.1,POSTGRES_PORT=5432,ENVIRONMENT=production,DEBUG=false,PORT=8000 \
  --add-cloudsql-instances <PROJECT_ID>:us-central1:crm-db
```

If you want Cloud Run to use a private IP Cloud SQL instance, configure a VPC connector and use the Cloud SQL instance's private IP as `POSTGRES_HOST`.

### Step 8: Deploy the frontend to Cloud Run

First determine the backend URL:

```powershell
gcloud run services describe crm-backend --platform managed --region us-central1 --format='value(status.url)'
```

Then deploy the frontend container:

```powershell
gcloud run deploy crm-frontend \
  --image us-central1-docker.pkg.dev/<PROJECT_ID>/crm-repo/crm-frontend:latest \
  --platform managed \
  --region us-central1 \
  --allow-unauthenticated \
  --set-env-vars REACT_APP_API_URL=https://<BACKEND_SERVICE_URL>/api/v1
```

### Step 9: Verify Cloud Run services

```powershell
gcloud run services list --platform managed --region us-central1
```

Inspect the backend and frontend URLs:

```powershell
gcloud run services describe crm-backend --platform managed --region us-central1 --format='value(status.url)'
gcloud run services describe crm-frontend --platform managed --region us-central1 --format='value(status.url)'
```

### Step 10: Access the frontend

Open the frontend service URL in a browser. The React app should call the backend API at the URL configured in `REACT_APP_API_URL`.

## Alternative: deploy using GCP Compute VM and Docker Compose

If you want to run the stack on a single GCP VM instead of Cloud Run:

1. Create a Compute Engine VM with Docker installed.
2. Copy the repo to the VM.
3. Use the local Compose file at `frontend/docker-compose.yml`
4. Run `docker compose up --build -d`

This is useful for staging but not recommended for production.

## Notes and best practices

- Use managed secrets rather than hard-coded passwords. For Cloud Run, use Secret Manager or `--set-secrets` when deploying services.
- For production, use Cloud SQL or a managed PostgreSQL service instead of a containerized database.
- Ensure `REACT_APP_API_URL` points to the backend Cloud Run service URL.
- Set `ENVIRONMENT=production` and `DEBUG=false` for deployed backend containers.
- Keep persistent data in cloud-managed storage and avoid local volumes in production.

## Example GCP workflow summary

1. Build backend and frontend images locally.
2. Push images to Artifact Registry or Container Registry.
3. Deploy the backend to Cloud Run.
4. Deploy the frontend to Cloud Run.
5. Configure Cloud SQL and backend environment variables.
6. Validate Cloud Run service URLs.
7. Open the frontend service URL.

## Useful commands

- Build backend: `docker build -t <image> backend/`
- Build frontend: `docker build -t <image> frontend/`
- Push image: `docker push <image>`
- Deploy backend: `gcloud run deploy crm-backend ...`
- Deploy frontend: `gcloud run deploy crm-frontend ...`
- List Cloud Run services: `gcloud run services list --platform managed --region us-central1`
- Describe a service: `gcloud run services describe <SERVICE> --platform managed --region us-central1`

---

This document gives you a repeatable path to run the full CRM stack locally in Docker and deploy it to GCP using Cloud Run and managed database services.
