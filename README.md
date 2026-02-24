# Data Pipeline Sample

A small **data pipeline** that pulls customer data from a mock API, stores it in PostgreSQL, and exposes it via a FastAPI service. Everything runs with **Docker Compose**.

---

## What This Project Does

1. **Mock server** – Serves sample customer JSON (e.g. from `data/customers.json`) and a health endpoint.
2. **Pipeline service** – Calls the mock server, ingests customers into the database, and exposes health + customer list + ingest APIs.
3. **PostgreSQL** – Stores ingested customers in a `customers` table.

End-to-end flow: **Mock server (source) → Pipeline (ingest + API) → PostgreSQL (storage)**.

---

## Project Structure

```
data-pipeline-sample/
├── docker-compose.yml      # Runs db, mock-server, and pipeline
├── mock-server/
│   ├── app.py              # Flask app: /api/health, /api/customers
│   ├── Dockerfile
│   ├── requirements.txt
│   └── data/
│       └── customers.json  # Sample customer data
├── pipeline-service/
│   ├── main.py             # FastAPI app: health, ingest, list customers
│   ├── services.py         # Fetches from mock-server and writes to DB
│   ├── models.py           # SQLAlchemy Customer model
│   ├── database.py         # DB engine and session
│   ├── Dockerfile
│   └── requirements.txt
└── README.md
```

---

## Services Overview

| Service       | Role                         | Port (host) | Tech        |
|---------------|------------------------------|-------------|------------|
| **db**        | PostgreSQL database          | 5433        | Postgres 15 |
| **mock-server** | Serves sample customers + health | **5001** | Flask       |
| **pipeline**  | Ingest + REST API             | 8000        | FastAPI     |

- **Port 5001** is used for the mock server (instead of 5000) to avoid conflicts with macOS AirPlay Receiver, which often uses 5000.

---

## Prerequisites

- **Docker** and **Docker Compose**
- (Optional) **curl** or a browser to hit the APIs

---

## Quick Start

### 1. Start everything

From the project root:

```bash
docker-compose up --build
```

This will:

- Start PostgreSQL on port **5433**
- Build and start the mock server on port **5001**
- Build and start the pipeline service on port **8000**

### 2. Check health

```bash
# Mock server
curl http://localhost:5001/api/health

# Pipeline service
curl http://localhost:8000/api/health
```

Expected: `{"status":"ok"}` from both.

### 3. Ingest customers (mock → database)

```bash
curl -X POST http://localhost:8000/api/ingest
```

Expected: `{"ingested": 2}` (or the number of records in `mock-server/data/customers.json`).

### 4. List customers (from database)

```bash
curl http://localhost:8000/api/customers
```

Returns the customers stored in PostgreSQL (after ingest).

### 5. Get raw data from mock server (no DB)

```bash
curl http://localhost:5001/api/customers
```

Returns the JSON from `data/customers.json`.

---

## API Reference

### Mock server (port 5001)

| Method | Path             | Description                    |
|--------|------------------|--------------------------------|
| GET    | `/api/health`    | Health check → `{"status":"ok"}` |
| GET    | `/api/customers` | Returns sample customers JSON  |

### Pipeline service (port 8000)

| Method | Path             | Description                              |
|--------|------------------|------------------------------------------|
| GET    | `/api/health`    | Health check → `{"status":"ok"}`         |
| POST   | `/api/ingest`    | Pull customers from mock server → DB     |
| GET    | `/api/customers` | List customers from database (up to 100) |

---

## Database

- **Host (from host machine):** `localhost`
- **Port:** `5433` (mapped from container’s 5432)
- **Database / user / password:** `postgres` / `postgres` / `postgres`
- **Connection URL (from host):**  
  `postgresql://postgres:postgres@localhost:5433/postgres`

The pipeline service uses the **customers** table:

- `id` (String, primary key)
- `name` (String)
- `email` (String, unique)

Tables are created automatically on pipeline startup via SQLAlchemy’s `Base.metadata.create_all()`.

---

## Running Without Docker

### Mock server

```bash
cd mock-server
pip install -r requirements.txt
python app.py
```

Runs at **http://localhost:5000** (Flask default).  
For `/api/customers` to work, `data/customers.json` must exist under `mock-server/`.

### Pipeline service

Requires a running Postgres (e.g. from Docker: start only the `db` service).

```bash
cd pipeline-service
pip install -r requirements.txt
export DATABASE_URL="postgresql://postgres:postgres@localhost:5433/postgres"
uvicorn main:app --reload --port 8000
```

To ingest from the mock server, the mock server must be reachable at the URL used in `services.py` (e.g. `http://localhost:5000/api/customers` if run locally).

---

## Troubleshooting

### Port 5000 already in use

On macOS, port 5000 is often used by **AirPlay Receiver**. This project maps the mock server to **5001** on the host to avoid that. Use:

```bash
curl http://localhost:5001/api/health
```

### Containers don’t start (e.g. “address already in use”)

- Check what’s using the port, e.g. `lsof -i :5001` or `lsof -i :8000`.
- Stop other apps using those ports, or change the port mappings in `docker-compose.yml`.

### Docker daemon not running

Start Docker Desktop (or your Docker daemon). Then run `docker-compose up --build` again.

### Pipeline can’t reach mock server

- Ensure both run in the same Compose project so the pipeline can use hostname `mock-server`.
- In Docker, the pipeline uses `http://mock-server:5000/api/customers` (container port 5000). Host port 5001 is only for your machine.

---

## Summary

- **Mock server:** Flask on **5001** (host), serves `/api/health` and `/api/customers`.
- **Pipeline:** FastAPI on **8000**, provides `/api/health`, `POST /api/ingest`, and `GET /api/customers`.
- **Database:** PostgreSQL on **5433**, stores ingested customers.
- **Flow:** `GET mock-server /api/customers` → `POST pipeline /api/ingest` → data written to Postgres → `GET pipeline /api/customers` reads from DB.

Use **http://localhost:5001** for the mock server and **http://localhost:8000** for the pipeline in all explanations and curl examples above.
