# Deployment & Local Setup Guide

This guide covers both the **live cloud deployment** (Neon PostgreSQL + GitHub Actions + Streamlit Community Cloud) and **local setup** (Docker Compose or manual Python).

**Live Dashboard:** [ai-pulse-genai-industry-trends-warehouse.streamlit.app](https://ai-pulse-genai-industry-trends-warehouse.streamlit.app/)  
**Repository:** [github.com/Shaikirfann25/AI-Pulse-GenAI-Industry-Trends-Warehouse](https://github.com/Shaikirfann25/AI-Pulse-GenAI-Industry-Trends-Warehouse)

---

## Cloud Deployment: Neon PostgreSQL + GitHub Actions + Streamlit Community Cloud

This repository includes [`.github/workflows/pipeline.yml`](../.github/workflows/pipeline.yml) to run `main.py` every 6 hours (UTC) plus manual dispatch, and [`.streamlit/config.toml`](../.streamlit/config.toml) pre-configured for headless cloud hosting.

### 1. Provision Neon PostgreSQL
1. Create a free PostgreSQL project on [Neon](https://neon.tech).
2. Click **Connect** and copy the **pooled** connection string (recommended for serverless/cloud apps):
   ```text
   postgresql://<USER>:<PASSWORD>@<HOST>/<DB>?sslmode=require
   ```
3. Both `postgres://` and `postgresql://` schemes are supported automatically (`config/settings.py` normalizes `postgres://` for SQLAlchemy 2.0), and `pool_pre_ping=True` recovers cleanly when Neon scales to zero.
4. Tables (`raw_ai_news` and `stg_ai_news`) are created automatically and idempotently on the first run of `python main.py`.

### 2. Configure GitHub Actions Secrets
In your GitHub repository go to **Settings → Secrets and variables → Actions → New repository secret** and add:

| Secret | Required | Description |
|---|---|---|
| `DATABASE_URL` | Yes | Neon PostgreSQL connection string (with `?sslmode=require`) |
| `GNEWS_API_KEY` | Yes | API key from [gnews.io](https://gnews.io) |
| `REDDIT_CLIENT_ID` | No | Optional Reddit app client ID (skipped automatically if unset) |
| `REDDIT_CLIENT_SECRET` | No | Optional Reddit app client secret (skipped automatically if unset) |

Then open **Actions → AI Pulse Data Pipeline → Run workflow** (`main`) to execute the pipeline manually and populate Neon.

### 3. Deploy on Streamlit Community Cloud
1. Go to [share.streamlit.io](https://share.streamlit.io) and sign in with GitHub.
2. Click **Create app** and configure:
   - **Repository:** `Shaikirfann25/AI-Pulse-GenAI-Industry-Trends-Warehouse`
   - **Branch:** `main`
   - **Main file path:** `dashboard/app.py`
3. Under **Advanced settings**:
   - **Python version:** `3.12` (matches `requirements.txt`)
   - **Secrets (TOML) — keep keys at the top level** (not inside a `[section]` table so Streamlit injects them into `os.environ`):
     ```toml
     DATABASE_URL = "postgresql://<USER>:<PASSWORD>@<HOST>/<DB>?sslmode=require"
     GNEWS_API_KEY = "<YOUR_GNEWS_API_KEY>"
     ```
4. Click **Deploy**.

### 4. Secret Handling Best Practices
- **Never commit** `.env`, `.neon`, or `.streamlit/secrets.toml` (all are in `.gitignore`).
- Store production credentials only in **GitHub Actions Secrets** and **Streamlit Community Cloud Secrets**.
- Rotate your Neon password or `GNEWS_API_KEY` immediately if a value is ever pasted into logs, screenshots, or commits.
- When using `neon init` locally, note that it mints a Neon MCP API key; revoke unused keys with `neon api-keys revoke <KEY_ID>`.

---

## 🚀 Recommended Local: Deployment via Docker Compose

The easiest and most robust way to deploy the AI Pulse pipeline is using Docker. This avoids local environment issues and automates PostgreSQL setup.

1. **Install Docker** and **Docker Compose** on your machine.
2. Clone the repository and configure `.env` with your API keys (the `DATABASE_URL` is already handled by Docker).
3. Run the following command in the project root:
   ```bash
   docker compose up --build -d
   ```
4. Docker will spin up the `postgres` database and the `ai-pulse-app` container. The pipeline (`main.py`) will run automatically on startup, followed by the Streamlit server.
5. Access the dashboard at [http://localhost:8501](http://localhost:8501).

---

## Alternative: Manual Local Setup

If you prefer to run the project without Docker, follow these steps:

### 1. PostgreSQL Setup

The pipeline requires a running PostgreSQL instance to store the data warehouse tables.

1. Download and install PostgreSQL from [postgresql.org](https://www.postgresql.org/download/).
2. During installation, set a password for the default `postgres` user.
3. Open `psql` (the command-line tool) or pgAdmin.
4. Create the project database:
   ```sql
   CREATE DATABASE ai_pulse_db;
   ```
   ```bash
   git clone https://github.com/Shaikirfann25/AI-Pulse-GenAI-Industry-Trends-Warehouse.git
   cd AI-Pulse-GenAI-Industry-Trends-Warehouse
   ```

2. **Create a Python virtual environment:**
   ```bash
   # Windows
   python -m venv venv
   .\venv\Scripts\Activate.ps1
   
   # macOS/Linux
   python3 -m venv venv
   source venv/bin/activate
   ```

3. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

---

## 3. Environment Variables Configuration

The project uses a `.env` file to securely manage database credentials and API keys.

1. Create a copy of the template file:
   ```bash
   # Windows
   copy .env.example .env
   
   # macOS/Linux
   cp .env.example .env
   ```

2. Open `.env` in a text editor and fill in your credentials:
   - `DATABASE_URL`: Typically `postgresql+psycopg2://postgres:YOUR_PASSWORD@localhost:5432/ai_pulse_db`
   - `GNEWS_API_KEY`: Get a free key from [gnews.io](https://gnews.io).
   - `REDDIT_CLIENT_ID` / `REDDIT_CLIENT_SECRET`: (Optional) Get from [reddit.com/prefs/apps](https://www.reddit.com/prefs/apps). The pipeline will skip Reddit automatically if these are missing.

---

## 4. Running the Data Pipeline

The pipeline is entirely orchestrated via `main.py`. This script creates the database schema, fetches from all sources concurrently, validates, scores, and inserts the data.

```bash
python main.py
```

**Expected Output:**
You should see a clean log of the ingestion process taking under 30 seconds, finishing with a `PIPELINE RUN SUMMARY` indicating the number of articles inserted into the Raw and Staging layers.

---

## 5. Launching the Analytics Dashboard

Once the data is populated in the database, launch the Streamlit frontend.

```bash
streamlit run dashboard/app.py
```

Streamlit will start a local server and automatically open the dashboard in your default web browser (typically at `http://localhost:8501`).

---

## Troubleshooting

- **"Database Offline" on Streamlit Community Cloud:** Confirm `DATABASE_URL` is a **top-level** key in Streamlit Secrets (not nested under `[postgres]`), includes `?sslmode=require`, and matches your active Neon branch.
- **Neon `channel_binding` error in GitHub Actions or older `libpq`:** If `psycopg2` reports an error on `channel_binding=require`, remove `&channel_binding=require` from the secret while keeping `?sslmode=require`.
- **"Connection Refused" / SQLAlchemy Errors (local):** Verify PostgreSQL is running and `DATABASE_URL` in `.env` has the right host, port, database name, and password.
- **`ModuleNotFoundError: No module named 'utils.logger'`:** Make sure you are on the latest `main` branch where `dashboard/app.py`, `dashboard/utils/db_helper.py`, and all pages place `_PROJECT_ROOT` at `sys.path[0]`.
- **GitHub Actions pipeline fails on missing key:** Check that both `DATABASE_URL` and `GNEWS_API_KEY` are configured under **Settings → Secrets and variables → Actions** (`REDDIT_CLIENT_ID` and `REDDIT_CLIENT_SECRET` are optional).
- **Reddit shows 0 articles:** Expected unless both `REDDIT_CLIENT_ID` and `REDDIT_CLIENT_SECRET` are configured and `praw` is installed.
