# Data Engineering Techs: GitHub + PyPI → Snowflake

This repository builds a small, repeatable ETL that collects metadata for 10 data-engineering technologies from **GitHub** and **PyPI**, normalizes/validates it, and **loads it into Snowflake**. Loads are **idempotent** via `MERGE` on `(AS_OF_DATE, CANONICAL_NAME)`.

---

## 1) Scope

### Sources
- **GitHub REST:** `/repos/{owner}/{repo}` → stars, forks, issues, watchers, language, topics, timestamps
- **PyPI JSON:** `/pypi/{package}/json` → latest version, number of releases, latest release timestamp

### Targets
- `DE_TECH.PUBLIC.TECH_DAILY_GITHUB`
- `DE_TECH.PUBLIC.TECH_DAILY_PYPI`
- `DE_TECH.PUBLIC.TECH_LATEST_SNAPSHOT` *(view: latest GitHub+PyPI per tech)*

### Technologies (config-driven)
apache_airflow, dbt, apache_spark, pandas, sqlalchemy, great_expectations, prefect, apache_kafka, snowflake_connector_python, duckdb  
*(See `config/tech_catalog.yml`)*

---

## 2) Repository Layout

```
.
├─ config/tech_catalog.yml
├─ sql/snowflake_ddl.sql
├─ src/
│  ├─ config.py              # env + catalog loader
│  ├─ utils.py               # helpers
│  ├─ extract/
│  │  ├─ github.py           # GitHub client (with retry)
│  │  └─ pypi.py             # PyPI client
│  ├─ transform/clean.py     # normalize → pandas DataFrames
│  ├─ validate/schema.py     # minimal pydantic checks
│  └─ load/snowflake_load.py # MERGE upsert (handles JSON/timestamps)
└─ pipeline.py
```

---

## 3) Setup

### 3.1 Python Environment

**macOS / Linux / WSL**
```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

**Windows PowerShell**
```powershell
python -m venv .venv
.venv\Scripts\Activate
pip install -r requirements.txt
```

### 3.2 Configuration

Copy and edit:
```bash
cp .env.example .env
```

**Required keys:**
- `SNOWFLAKE_ACCOUNT` 
- `SNOWFLAKE_USER`, `SNOWFLAKE_PASSWORD`
- `SNOWFLAKE_WAREHOUSE` (e.g. `COMPUTE_WH`)
- `SNOWFLAKE_DATABASE` = `DE_TECH`
- `SNOWFLAKE_SCHEMA` = `PUBLIC`
- `SNOWFLAKE_ROLE` = `ACCOUNTADMIN`
- `GITHUB_TOKEN` *(optional but recommended to avoid rate limits)*


### 3.3 Snowflake Objects

In Snowflake Web UI → Worksheet:
```sql
USE ROLE ACCOUNTADMIN;
USE WAREHOUSE COMPUTE_WH;
-- Paste contents of sql/snowflake_ddl.sql and run
```

Creates database, schema, 2 tables, and a view.

---

## 4) Run

```bash
python pipeline.py
```

**Expected log:**
```
loaded github=10 pypi=10
```

**Verify in Snowflake**
```sql
SELECT COUNT(*) FROM TECH_DAILY_GITHUB;
SELECT COUNT(*) FROM TECH_DAILY_PYPI;
SELECT * FROM TECH_LATEST_SNAPSHOT ORDER BY CANONICAL_NAME;
```

---

## 5) Load Semantics (Idempotency)

- Natural key: `(AS_OF_DATE, CANONICAL_NAME)`.
- Re-running on the same date **updates** the row (no duplicates).
- A new day creates a new daily record.


---

## 6) Data Model (Selected Fields)

### TECH_DAILY_GITHUB
- `AS_OF_DATE` DATE  
- `CANONICAL_NAME` STRING  
- `REPO_FULL_NAME` STRING  
- `STARS`, `FORKS`, `OPEN_ISSUES`, `WATCHERS` NUMBER  
- `DEFAULT_BRANCH`, `LICENSE`, `PRIMARY_LANGUAGE` STRING  
- `TOPICS` ARRAY  
- `PULLED_AT`, `PUSHED_AT`, `CREATED_AT`, `UPDATED_AT`, `LATEST_RELEASE_AT` TIMESTAMP_TZ  
- `RAW_JSON` VARIANT

### TECH_DAILY_PYPI
- `AS_OF_DATE` DATE  
- `CANONICAL_NAME` STRING  
- `PACKAGE_NAME`, `VERSION` STRING  
- `RELEASE_COUNT` NUMBER  
- `LATEST_RELEASE_AT` TIMESTAMP_TZ  
- `DOWNLOADS_LAST_30D` NUMBER *(nullable)*  
- `RAW_JSON` VARIANT

> Some fields can be `NULL` when not provided by the source (e.g., repos without releases).

---

## 7) Configuration-Driven

`config/tech_catalog.yml` is the single source of truth:
```yaml
- canonical_name: pandas
  github_repo: pandas-dev/pandas
  pypi: pandas
```
Add/remove entries → re-run the pipeline.

---

## 8) Troubleshooting

- **GitHub 403 (rate limit)** → set `GITHUB_TOKEN` in `.env`.
- **No rows inserted** → confirm warehouse is running and `.env` matches your Snowflake URL.
- **Binding errors** → loader converts timestamps to ISO (`TO_TIMESTAMP_TZ`) and JSON via `PARSE_JSON`.

---

**License:** for assessment/demo use.
