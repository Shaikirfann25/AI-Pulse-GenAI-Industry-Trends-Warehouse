# AI Pulse — GenAI Industry Trends Warehouse

> **Automatically ingests AI news from multiple public APIs, stores it in a PostgreSQL warehouse, validates and transforms it, scores it with a proprietary Intelligence Score, and serves it through a production-ready Streamlit analytics dashboard.**

![Python](https://img.shields.io/badge/Python-3.12-blue?logo=python)
![PostgreSQL](https://img.shields.io/badge/PostgreSQL-16-336791?logo=postgresql)
![SQLAlchemy](https://img.shields.io/badge/SQLAlchemy-2.0-red)
![Pandas](https://img.shields.io/badge/Pandas-2.1-150458?logo=pandas)
![Streamlit](https://img.shields.io/badge/Streamlit-1.57+-FF4B4B?logo=streamlit)
![Plotly](https://img.shields.io/badge/Plotly-6.5-3f4f75?logo=plotly)
![PRAW](https://img.shields.io/badge/PRAW-7.7.1-FF4500?logo=reddit)
[![AI Pulse Data Pipeline](https://github.com/Shaikirfann25/AI-Pulse-GenAI-Industry-Trends-Warehouse/actions/workflows/pipeline.yml/badge.svg)](https://github.com/Shaikirfann25/AI-Pulse-GenAI-Industry-Trends-Warehouse/actions/workflows/pipeline.yml)
![Tests](https://img.shields.io/badge/Tests-34%20passing-brightgreen)
![License](https://img.shields.io/badge/License-MIT-green)
![Status](https://img.shields.io/badge/Status-Live%20in%20Production-brightgreen)
![Maintainability](https://img.shields.io/badge/Maintainability-A-brightgreen)
![Code Quality](https://img.shields.io/badge/Code%20Quality-Flake8%20Passed-blue)

**Live Dashboard:** [ai-pulse-genai-industry-trends-warehouse.streamlit.app](https://ai-pulse-genai-industry-trends-warehouse.streamlit.app/)  
**GitHub Repository:** [github.com/Shaikirfann25/AI-Pulse-GenAI-Industry-Trends-Warehouse](https://github.com/Shaikirfann25/AI-Pulse-GenAI-Industry-Trends-Warehouse)

---

## 📌 Project Overview
**AI Pulse** is a Data Engineering portfolio project built during a 5-week internship (June–July 2026) and deployed end-to-end in the cloud. It simulates real Junior Data Engineer work at a startup delivering insights on the Generative AI industry.

It evolved from a local API → PostgreSQL script into a live, automated cloud analytics platform backed by **Neon PostgreSQL**, **GitHub Actions** (scheduled ETL every 6 hours), and **Streamlit Community Cloud**, validated with 30 automated tests.

---

## 🚨 Business Problem
Analysts and researchers at AI Pulse currently spend **3–5 hours per day** manually browsing news websites to understand trends in the Generative AI space. This process is:
- **Inconsistent** — different analysts use different sources.
- **Non-reproducible** — no historical data is saved for trend analysis.
- **Slow** — analysis is always behind real-time events.
- **Narrow** — relying on a single source misses community-driven insights.

## 💡 Solution
Build a reusable multi-source data pipeline that automatically collects AI news every day from GNews, Hacker News, and Reddit. Store it in a structured warehouse, assign an *AI Intelligence Score* to filter out noise, and present actionable insights through a premium, Bloomberg-style Executive Dashboard.

---

## 🏗️ Architecture Diagram
```mermaid
graph TD;
    G[GNews API] --> P["GitHub Actions ETL (every 6h)"]
    H[Hacker News API] --> P
    Red["Reddit API (optional)"] --> P
    P --> R["raw_ai_news (Neon PostgreSQL)"]
    R --> V[Pandas Validation]
    V --> T[Data Transformation]
    T --> S["AI Intelligence Scoring (0-100)"]
    S --> St["stg_ai_news (Neon PostgreSQL)"]
    St --> A[SQL Analytics Layer]
    A --> UI["Streamlit Community Cloud Dashboard"]
```

---

## 🗄️ Database Design
Both tables live in PostgreSQL (hosted on **Neon**) and enforce idempotency via unique `url` constraints (`INSERT ... ON CONFLICT (url) DO NOTHING`):

| Table | Layer | Key Columns | Constraints |
|---|---|---|---|
| `raw_ai_news` | Raw / audit | `id`, `title`, `source`, `author`, `description`, `published_at`, `url`, `category`, `ingested_at` | `PRIMARY KEY (id)`, `UNIQUE (url)` (`uq_raw_ai_news_url`) |
| `stg_ai_news` | Staging / analytics | Core columns + `intelligence_score`, `score_category`, `is_valid`, `validation_notes`, `keywords_found`, `processed_at` | `PRIMARY KEY (id)`, `UNIQUE (url)` (`uq_stg_ai_news_url`) |

---

## 🌊 Data Flow
1. **Ingestion Layer:** Concurrent fetching (via `ThreadPoolExecutor`) pulls articles/posts from GNews, Hacker News, and Reddit.
2. **Raw Layer (`raw_ai_news`):** Immutable, append-only PostgreSQL table acting as a historical audit trail.
3. **Processing Layer:** Drops bad records, normalizes publishers, cleans titles.
4. **Scoring Layer:** Assigns a 0-100 score based on keyword presence, recency, and source credibility.
5. **Staging Layer (`stg_ai_news`):** The clean, analytics-ready table queried exclusively by the dashboard.
6. **Analytics Layer:** Streamlit pages cache queries (`@st.cache_data`) for instantaneous interactive charts.

---

## 📸 Screenshots

- ![Dashboard Overview](docs/images/overview.png)
- ![Source Analytics](docs/images/source_analytics.png)
- ![News Explorer](docs/images/news_explorer.png)

---

## ✨ Features
- **Concurrent Fetching:** Optimized Hacker News REST API fetching drops runtime from ~200s to <20s.
- **Medallion Architecture:** strict separation between Raw and Staging tables.
- **Data Quality Validations:** 5 rigorous pandas checks.
- **AI Intelligence Scoring:** Custom heuristic algorithm ranking 0-100.
- **7-Page Premium Dashboard:**
  - `Overview`
  - `News Explorer`
  - `Analytics`
  - `Top AI News`
  - `Source Analytics`
  - `Insights`
  - `About`
- **Idempotency:** Pipeline can be run infinitely without duplicating historical data (`ON CONFLICT` constraints).

---

## 🛠️ Technology Stack
| Component | Technology | Purpose |
|---|---|---|
| **Language** | Python 3.12 | Core ingestion and transformation scripts |
| **Warehouse** | PostgreSQL 16 (Neon) | Serverless ACID-compliant cloud storage |
| **ORM** | SQLAlchemy 2.0 | Python-to-SQL mapping and connection pooling |
| **Data Processing** | Pandas 2.1 | Data validation and transformation |
| **Orchestration** | GitHub Actions | Automated ETL pipeline every 6 hours + manual dispatch |
| **Hosting** | Streamlit Community Cloud | Public live dashboard hosting |
| **Dashboard** | Streamlit 1.57+ | Web UI Framework |
| **Visualization** | Plotly 6.5 | Interactive Charts |
| **Containerization** | Docker & Docker Compose | Reproducible local setup |
| **Testing** | Pytest | Automated test suite (30 passing tests) |
| **Code Quality** | Flake8 | Linter for unused imports and variables |

---

## 📁 Folder Structure
```text
ai-pulse-warehouse/
├── analytics/         # SQL query functions for the UI
├── config/            # Centralized settings and constants
├── dashboard/         # Streamlit UI
│   ├── app.py         # Entry point (Home Page)
│   ├── components/    # Reusable UI widgets (cards, sidebar)
│   ├── pages/         # Multi-page routing
│   └── utils/         # Caching and formatters
├── database/          # SQLAlchemy schemas and DB connection
├── docs/              # Deployment and Presentation documentation
├── ingestion/         # API clients (GNews, HN, Reddit)
├── processing/        # Validator, Transformer, and Scorer
├── scripts/           # DB migration and utility scripts
├── tests/             # Pytest suite
├── .env.example       # Secrets template
├── main.py            # Pipeline orchestrator
└── README.md
```

---

## ☁️ Cloud Deployment (Live Stack)
AI Pulse runs in production with a zero-cost cloud architecture — see [docs/DEPLOYMENT.md](docs/DEPLOYMENT.md) for full details and troubleshooting:
1. **Neon PostgreSQL:** Serverless Postgres database hosting `raw_ai_news` and `stg_ai_news` (tables are created automatically on the first pipeline run).
2. **GitHub Actions** ([`.github/workflows/pipeline.yml`](.github/workflows/pipeline.yml)): Runs `python main.py` every 6 hours (and on manual `workflow_dispatch`) using repository secrets `DATABASE_URL`, `GNEWS_API_KEY`, and optional `REDDIT_CLIENT_ID` / `REDDIT_CLIENT_SECRET`.
3. **Streamlit Community Cloud:** Serves `dashboard/app.py` on Python `3.12` using top-level TOML secrets (`DATABASE_URL`, `GNEWS_API_KEY`) — live at [ai-pulse-genai-industry-trends-warehouse.streamlit.app](https://ai-pulse-genai-industry-trends-warehouse.streamlit.app/).

---

## 🚀 Local Installation & Environment Variables
See [docs/DEPLOYMENT.md](docs/DEPLOYMENT.md) for Docker Compose and full setup instructions.

```bash
# 1. Clone repository
git clone https://github.com/Shaikirfann25/AI-Pulse-GenAI-Industry-Trends-Warehouse.git
cd AI-Pulse-GenAI-Industry-Trends-Warehouse

# 2. Setup Virtual Environment
python -m venv venv
source venv/bin/activate  # Or .\venv\Scripts\Activate.ps1 on Windows

# 3. Install dependencies
pip install -r requirements.txt

# 4. Configure .env
cp .env.example .env
# Fill in DATABASE_URL and GNEWS_API_KEY
```

---

## ⚙️ Running Pipeline & Dashboard

**1. Run the Pipeline:**
```bash
python main.py
```
*Expected: 15-30s runtime, zero errors, populates both `raw_ai_news` and `stg_ai_news`.*

**2. Run the Dashboard:**
```bash
streamlit run dashboard/app.py
```
*Expected: Opens in browser at `http://localhost:8501`. Bloomberg-style luxury UI.*

---

## 🧪 Testing
We maintain a strict testing standard.
```bash
pytest tests/ -v
```
*(30 tests passed in <1s)*

---


---

## 🔮 Future Roadmap
- **Completed:** Multi-source ingestion (GNews + HN + optional Reddit), Docker Compose, Neon PostgreSQL, automated GitHub Actions ETL, and live Streamlit Community Cloud deployment.
- **Next:** Integrate an LLM/NLP layer for sentiment analysis, topic clustering, and automatic article summarization.
- **Scale:** Add Apache Airflow / dbt models for richer analytical marts (`fct_` / `dim_` tables) and alerting on breaking AI events.

---

## 🧠 Lessons Learned
- **Concurrency is King:** An I/O bound loop hitting an API 100 times sequentially will choke the pipeline. `ThreadPoolExecutor` is vital.
- **Separation of Concerns:** Hardcoding layout config (like `use_container_width`) globally inside Streamlit will crash certain elements. Passing parameters directly to specific functions prevents regressions.
- **Quiet Luxury UI:** Restraint in color (using only gold, green, grey, and black) creates significantly more trust and professionalism than using default bright Streamlit colors.
