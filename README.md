# AgentOps: Enterprise AI Agent Analytics & Observability Platform

![Python](https://img.shields.io/badge/Python-3.11%2B-blue)
![Snowflake](https://img.shields.io/badge/Snowflake-Data%20Warehouse-0078D4)
![AWS](https://img.shields.io/badge/AWS-S3-FF9900)
![FastAPI](https://img.shields.io/badge/FastAPI-REST%20API-009688)
![dbt](https://img.shields.io/badge/dbt-Transformations-FF6849)
![Airflow](https://img.shields.io/badge/Airflow-Orchestration-017CEE)
![Docker](https://img.shields.io/badge/Docker-Containerized-2496ED)
![License](https://img.shields.io/badge/License-MIT-green)

**🔗 Live Demo:** [Dashboard](https://agentops-dashboard.onrender.com) · [API Docs](https://agentops-yvj0.onrender.com/docs) · [API Health Check](https://agentops-yvj0.onrender.com/health)

*Both services run on Render's free tier, so the first request after a period of inactivity can take 30-50 seconds to wake up — that delay is expected, not a bug.*

## Overview

**AgentOps** is a data engineering platform that monitors, analyzes, and optimizes enterprise AI agent usage through an automated ETL pipeline, dimensional data modeling, and a real-time analytics API and dashboard.

This project demonstrates a complete modern data stack for a real-world problem: **observing and optimizing AI agent operations at scale**.

## Business Problem

Companies running multiple AI agents across departments (customer support, code generation, HR assistance, etc.) need visibility into:
- Which AI models cost the most?
- Which agents or prompts fail most often?
- Which department uses AI the most, and at what cost?
- What's the overall latency and reliability of the system?

**AgentOps solves this** by turning raw AI usage logs into governed analytics tables, exposed through a REST API and an interactive dashboard.

## Architecture

```
┌─────────────────────────────────────────────────────────────┐
│                  DATA SOURCE                                 │
│    100,000 Synthetic AI Agent Interactions (Prompts/Responses)│
│    500 Users · 10 AI Agents                                  │
└──────────────────────┬────────────────────────────────────────┘
                       ↓
┌─────────────────────────────────────────────────────────────┐
│        DATA GENERATION LAYER (Python + Faker)                │
│  • Generates users, agents, prompts, and responses           │
│  • Output: 4 CSV files                                        │
└──────────────────────┬────────────────────────────────────────┘
                       ↓
┌─────────────────────────────────────────────────────────────┐
│           AWS S3 DATA LAKE (Cloud Storage)                    │
│  • raw/       → original CSVs (100K prompts & responses)     │
│  • processed/ → validated CSVs after cleaning                │
└──────────────────────┬────────────────────────────────────────┘
                       ↓
┌─────────────────────────────────────────────────────────────┐
│      DATA QUALITY LAYER (Pandas)                              │
│  • Drop duplicate primary keys                                │
│  • Drop rows with nulls in critical fields                    │
│  • Enforce referential integrity (orphan removal)             │
│  • Validate numeric fields (latency, tokens, cost)            │
└──────────────────────┬────────────────────────────────────────┘
                       ↓
┌─────────────────────────────────────────────────────────────┐
│    SNOWFLAKE DATA WAREHOUSE — Bronze Layer (RAW schema)       │
│  • users, ai_agents, prompts, responses                       │
│  • Bulk-loaded via write_pandas (staged COPY, not row inserts)│
└──────────────────────┬────────────────────────────────────────┘
                       ↓
┌─────────────────────────────────────────────────────────────┐
│      dbt TRANSFORMATION LAYER — Silver + Gold (ANALYTICS)     │
│  Silver — Staging Views (4):                                  │
│  • stg_users, stg_agents, stg_prompts, stg_responses          │
│                                                                 │
│  Gold — Star Schema (4):                                       │
│  • dim_users, dim_agents (dimensions)                          │
│  • fact_requests, fact_cost (facts)                            │
│                                                                 │
│  16 automated dbt tests (unique, not_null, accepted_values)   │
└──────────────────────┬────────────────────────────────────────┘
                       ↓
┌─────────────────────────────────────────────────────────────┐
│     ANALYTICS API LAYER (FastAPI) — 8 endpoints, tested       │
│  • GET /health                                                 │
│  • GET /api/v1/summary                                         │
│  • GET /api/v1/cost-by-model                                   │
│  • GET /api/v1/cost-by-department                              │
│  • GET /api/v1/latency                                         │
│  • GET /api/v1/agents/health                                   │
│  • GET /api/v1/department-usage                                │
│  • GET /api/v1/quality-score                                   │
└──────────────────────┬────────────────────────────────────────┘
                       ↓
┌─────────────────────────────────────────────────────────────┐
│   VISUALIZATION LAYER (Streamlit + Plotly)                    │
│  • Executive dashboard, cost analytics, performance,           │
│    user/department analytics, agent health, data quality       │
└──────────────────────┬────────────────────────────────────────┘
                       ↓
┌─────────────────────────────────────────────────────────────┐
│  ORCHESTRATION (Apache Airflow) — DAG defined, @hourly         │
│  • generate → upload_s3 → clean → load_snowflake → dbt_run    │
│    → dbt_test                                                  │
│  Note: written and validated for syntax; not yet run on a      │
│  scheduler in this environment (see "Known Limitations" below) │
└──────────────────────┬────────────────────────────────────────┘
                       ↓
┌─────────────────────────────────────────────────────────────┐
│    DEPLOYMENT (Docker)                                         │
│  • Containerized FastAPI service                               │
│  • docker-compose for local development                        │
└─────────────────────────────────────────────────────────────┘
```

## Technology Stack

| Layer | Technology | Purpose |
|-------|-----------|---------|
| **Data Generation** | Python, Faker | Realistic synthetic AI usage logs |
| **Cloud Storage** | AWS S3 | Data lake for raw and processed data |
| **Data Quality** | Pandas | Dedup, null handling, referential integrity |
| **Data Warehouse** | Snowflake | Cloud analytics warehouse |
| **Transformations** | dbt, SQL | Modeling with automated tests |
| **Analytics API** | FastAPI, Python | REST endpoints serving Gold-layer data |
| **Visualization** | Streamlit, Plotly | Interactive dashboard |
| **Orchestration** | Apache Airflow | DAG defined for hourly automation |
| **Containerization** | Docker | FastAPI deployment |
| **Version Control** | Git, GitHub | Code management |

## Project Statistics (Verified)

### Data Volume
- **100,000** synthetic prompts and 100,000 synthetic responses generated
- **500** unique users across 6 departments
- **10** AI agents (GPT-4, GPT-4-turbo, Claude 3 Opus/Sonnet, Gemini Pro)
- **100,000 / 100,000** rows survived the Pandas data quality layer — the generator builds every foreign key from its own parent tables, so this synthetic dataset has referential integrity by construction. In a real-world dataset from live API logs, the same cleaning logic would catch and drop nulls, duplicates, and orphaned records; here it validates a clean dataset rather than repairing a dirty one.

### Pipeline Steps (all run and verified against the 100K dataset)
1. `data_generator.py` → 500 users, 10 agents, 100,000 prompts, 100,000 responses
2. `s3_uploader.py` → uploads all 4 CSVs to `s3://<bucket>/raw/`
3. `data_cleaner.py` → reads from `raw/`, validates, writes to `s3://<bucket>/processed/`
4. `snowflake_loader.py` → bulk-loads cleaned data into Snowflake `RAW` schema via `write_pandas`
5. `dbt run` → builds 4 staging views + 4 mart tables (8 models total)
6. `dbt test` → **16/16 tests passing** (unique + not_null + accepted_values across staging and mart)
7. `api/main.py` → FastAPI serves 8 endpoints querying the Gold layer
8. `dashboard/app.py` → Streamlit dashboard calls the API and renders Plotly charts

### dbt Run Output (actual)
```
Found 8 models, 4 seeds, 16 data tests, 4 sources, 537 macros
...
5 of 8 OK created sql table model ANALYTICS.dim_agents ...... [SUCCESS 10 in 0.82s]
6 of 8 OK created sql table model ANALYTICS.fact_cost ........ [SUCCESS 100000 in 0.93s]
7 of 8 OK created sql table model ANALYTICS.fact_requests ..... [SUCCESS 100000 in 1.03s]
8 of 8 OK created sql table model ANALYTICS.dim_users ......... [SUCCESS 500 in 1.37s]

Done. PASS=8 WARN=0 ERROR=0 SKIP=0 NO-OP=0 TOTAL=8
```

```
Done. PASS=16 WARN=0 ERROR=0 SKIP=0 NO-OP=0 TOTAL=16
```

## Key Features

- **End-to-End Pipeline** — synthetic generation through a live analytics dashboard, every step actually run against the full 100K dataset
- **Data Quality by Design** — Pandas validation layer with dedup, null checks, and referential integrity enforcement, backed by 16 automated dbt tests downstream
- **Star Schema Modeling** — proper fact/dimension separation in the Gold layer
- **Bulk-Loading, Not Row-by-Row** — Snowflake loads use `write_pandas` (staged COPY) rather than per-row `INSERT` statements, so the loader stays fast as data volume grows
- **Real REST API** — 8 FastAPI endpoints, each tested against live Snowflake data
- **Interactive Dashboard** — Streamlit + Plotly, calling the API rather than querying Snowflake directly
- **Containerized** — Dockerfile + docker-compose for the FastAPI service

## Known Limitations (stated honestly)

- **Airflow DAG is written and syntax-checked, not yet executed on a live scheduler.** Apache Airflow does not run natively on Windows (it depends on POSIX-only features), so this DAG was developed and validated for correctness but has not been run end-to-end on an actual Airflow instance. Running it would require Docker or a Linux/WSL environment — a natural next step.
- **Dataset is synthetic**, generated with guaranteed-valid foreign keys. This is intentional (it keeps the project reproducible and free of real user data), but it does mean the cleaning layer isn't currently rejecting real messy data — that would need a real or intentionally-corrupted dataset to demonstrate.
- **Both services run on Render's free tier**, which spins down after a period of inactivity — the first request after idling can take 30-50 seconds to respond while the container restarts. This is a hosting-tier limitation, not an application bug.
- **FastAPI opens a new Snowflake connection per request** rather than using a connection pool. This is fine for a portfolio demo's traffic level, but would need pooling (e.g. via a persistent connection or a lightweight pool) before handling sustained concurrent load.

## Getting Started

### Prerequisites
- Python 3.11+
- AWS S3 access (free tier eligible)
- Snowflake trial account
- Docker (optional, for containerized FastAPI)

### Installation

1. **Clone repository:**
```bash
git clone https://github.com/vishnumutha1410/AgentOps.git
cd AgentOps
```

2. **Set up virtual environment:**
```bash
python -m venv venv
source venv/bin/activate   # Windows: .\venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

3. **Configure credentials** — create a `.env` file (never committed):
```
SNOWFLAKE_ACCOUNT=your_account
SNOWFLAKE_USER=your_user
SNOWFLAKE_PASSWORD=your_password
SNOWFLAKE_WAREHOUSE=COMPUTE_WH
SNOWFLAKE_DATABASE=AGENTOPS_DB
SNOWFLAKE_SCHEMA=RAW
AWS_ACCESS_KEY_ID=your_key
AWS_SECRET_ACCESS_KEY=your_secret
AWS_S3_BUCKET=your_bucket
AWS_REGION=us-east-1
```

### Running the Pipeline

```bash
# 1. Generate synthetic data (500 users, 10 agents, 100K prompts, 100K responses)
python scripts/data_generator.py

# 2. Upload raw data to S3
python scripts/s3_uploader.py

# 3. Clean and validate (reads S3 raw/, writes S3 processed/)
python scripts/data_cleaner.py

# 4. Bulk-load cleaned data into Snowflake
python scripts/snowflake_loader.py

# 5. Build and test the dbt models
dbt run
dbt test

# 6. Start the FastAPI server
python api/main.py

# 7. In a separate terminal, start the Streamlit dashboard
streamlit run dashboard/app.py
```

### Docker (FastAPI, local)

```bash
docker-compose up
```

Access at: `http://localhost:8002`

### Public Deployment (Render)

Both services are deployed on Render as separate Docker web services:

| Service | Dockerfile | Public URL |
|---------|-----------|------------|
| FastAPI | `Dockerfile` | https://agentops-yvj0.onrender.com |
| Streamlit Dashboard | `Dockerfile.dashboard` | https://agentops-dashboard.onrender.com |

The dashboard's `API_BASE_URL` environment variable is set to the FastAPI service's public URL (`https://agentops-yvj0.onrender.com/api/v1`), so it queries the live API rather than `localhost`. Both services read Render's dynamically-assigned `PORT` rather than a hardcoded port, so this same setup would work on any similar container hosting platform.

## Project Structure

```
AgentOps/
├── scripts/
│   ├── data_generator.py       # Generates 500 users, 10 agents, 100K prompts/responses
│   ├── s3_uploader.py          # Uploads raw CSVs to S3
│   ├── data_cleaner.py         # Pandas data quality layer (S3 raw/ -> S3 processed/)
│   └── snowflake_loader.py     # Bulk-loads cleaned data into Snowflake via write_pandas
├── models/
│   ├── staging/                # Silver layer (4 views)
│   │   ├── stg_users.sql
│   │   ├── stg_agents.sql
│   │   ├── stg_prompts.sql
│   │   ├── stg_responses.sql
│   │   ├── sources.yml
│   │   └── schema.yml          # dbt tests for staging models
│   └── mart/                   # Gold layer (4 tables)
│       ├── dim_users.sql
│       ├── dim_agents.sql
│       ├── fact_requests.sql
│       ├── fact_cost.sql
│       └── schema.yml          # dbt tests for mart models
├── dbt_project.yml
├── api/
│   └── main.py                 # FastAPI app, 8 endpoints
├── airflow/
│   └── dags/
│       └── agentops_pipeline.py   # Hourly DAG (written, not yet run on a live scheduler)
├── dashboard/
│   └── app.py                  # Streamlit dashboard
├── Dockerfile
├── docker-compose.yml
├── requirements.txt
├── .env                         # Local only, git-ignored
└── README.md
```

## Testing & Validation

### FastAPI Endpoints

```bash
curl http://localhost:8002/health
curl http://localhost:8002/api/v1/summary
curl http://localhost:8002/api/v1/cost-by-model
curl http://localhost:8002/api/v1/cost-by-department
curl http://localhost:8002/api/v1/latency
curl http://localhost:8002/api/v1/agents/health
curl http://localhost:8002/api/v1/department-usage
curl http://localhost:8002/api/v1/quality-score
```

Interactive API docs available at `http://localhost:8002/docs` (FastAPI's built-in Swagger UI).

### dbt Testing

```bash
dbt run                        # Build all 8 models
dbt test                       # Run all 16 tests
dbt run --select staging       # Build staging layer only
dbt run --select mart          # Build mart layer only
```

## Snowflake Schema

### Bronze Layer (RAW — immutable source)
- `users` — 500 records
- `ai_agents` — 10 records
- `prompts` — 100,000 records
- `responses` — 100,000 records

### Silver Layer (ANALYTICS — staging views)
- `stg_users`, `stg_agents`, `stg_prompts`, `stg_responses`

### Gold Layer (ANALYTICS — star schema)
- `dim_users` — 500 rows
- `dim_agents` — 10 rows
- `fact_requests` — 100,000 rows
- `fact_cost` — 100,000 rows

## dbt Tests (16 total, all passing)

| Model | Column | Tests |
|-------|--------|-------|
| stg_users | user_id | unique, not_null |
| stg_agents | agent_id | unique, not_null |
| stg_prompts | prompt_id, user_id, agent_id | unique/not_null, not_null, not_null |
| stg_responses | response_id, prompt_id | unique/not_null, not_null |
| dim_users | user_id | unique, not_null |
| dim_agents | agent_id | unique, not_null |
| fact_requests | success | accepted_values (true/false) |

## Airflow DAG (written, syntax-validated)

**DAG ID:** `agentops_pipeline`
**Schedule:** `@hourly`
**Retries:** 2 attempts, 5-minute delay

**Task sequence:**
```
generate_synthetic_data → upload_to_s3 → clean_data_pandas
  → load_snowflake → dbt_run → dbt_test
```

This DAG was developed and checked for syntactic correctness but has not yet been executed against a live Airflow scheduler — Airflow requires POSIX features unavailable on native Windows. Running it end-to-end (via Docker or WSL) is the next planned step.

## Skills Demonstrated

### Data Engineering
- ETL pipeline design across cloud storage and a data warehouse
- Data quality validation (dedup, null handling, referential integrity)
- Medallion architecture (Bronze / Silver / Gold)
- Bulk-loading patterns (`write_pandas`) vs. naive row-by-row inserts
- Workflow orchestration design (Airflow DAG)

### Analytics & Modeling
- Star schema design (fact and dimension tables)
- dbt staging + mart layering
- Automated data testing (`unique`, `not_null`, `accepted_values`)

### Cloud & DevOps
- AWS S3 data lake structure (raw/processed separation)
- Docker containerization
- Secrets management via environment variables (`.env`, never committed)

### Software Engineering
- RESTful API design (FastAPI)
- Interactive dashboard development (Streamlit + Plotly)
- Git version control, including a full credential-leak remediation and history rewrite

## Security Notes

Earlier in development, Snowflake credentials were briefly committed to this repository in plaintext. This was caught during a security review, the exposed password was **rotated immediately**, and the credential was **purged from the entire git history** using `git filter-repo` (verified via a fresh clone showing zero matches). All configuration now uses environment variables loaded from a local, git-ignored `.env` file. This is mentioned here deliberately — recognizing and correctly remediating a credential leak is itself a real data engineering skill worth being upfront about.

## Repository Stats

- **11 Git commits**, including one dedicated to a full security remediation pass
- **8 dbt models**, **16 passing tests**
- **8 FastAPI endpoints**, all manually tested against live Snowflake data
- **1 Airflow DAG** (6 tasks, written and validated, not yet executed live)
- **1 Streamlit dashboard** (6 pages)

## Future Enhancements

- [ ] Run the Airflow DAG end-to-end via Docker or WSL
- [ ] PySpark for distributed processing at 1M+ rows
- [ ] Real-time streaming ingestion (Kafka)
- [ ] ML-based anomaly detection on latency/cost
- [ ] Slack alerting integration for pipeline failures
- [ ] Snowflake connection pooling for the API under sustained load
- [ ] Upgrade off Render's free tier to eliminate cold-start delay

## License

MIT License — see LICENSE file for details

## Author

**Vishnu Mutha**
GitHub: [@vishnumutha1410](https://github.com/vishnumutha1410)

---

**Built with Python, Pandas, AWS S3, Snowflake, dbt, FastAPI, Streamlit, Airflow, and Docker**

**Last verified:** July 10, 2026 — full pipeline re-run end-to-end against 100,000 rows, 8/8 dbt models and 16/16 dbt tests passing.
