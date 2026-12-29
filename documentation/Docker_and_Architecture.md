# Docker & System Architecture — Group H

**Project:** Job Market and Tech Skills Demand Analysis Using Big Data Analytics and Machine Learning  
**Institution:** Arba Minch University — Institute of Technology, Faculty of Computing and Software Engineering  
**Course:** Big Data Analytics & Business Intelligence (Section A, Group H)

---

## 1. Architecture Overview

The project uses a containerised, single-host big data environment built on Docker Desktop for Windows. Apache Spark 3.5.10 provides distributed-style local processing (`local[*]`), Apache Zeppelin 0.12.1 provides the interactive PySpark notebook interface, and the host Python environment supports supplementary analytics, chart generation, Power BI export preparation, and report automation.

```mermaid
flowchart LR
    subgraph Host["Windows Host"]
        RAW["dataset/raw/<br/>CSV datasets"]
        PROC["dataset/processed/<br/>Parquet + BI CSV exports"]
        NB["notebooks/<br/>.zpln exports"]
        PY["Python 3.13 analytical tools<br/>pandas, scikit-learn, matplotlib"]
        PBI["Power BI datasets, charts, docs"]
    end

    subgraph Docker["Docker Desktop (Linux containers)"]
        SPARKCOPY["grouph-spark-copy<br/>apache/spark:3.5.10<br/>populates Spark distribution volume"]
        ZEP["grouph-zeppelin<br/>apache/zeppelin:0.12.1<br/>REST API :8080, Spark UI :4040"]
        VOL[("bigdataproject_spark_distribution<br/>persistent Docker volume")]
    end

    RAW -->|bind mount /data/raw| ZEP
    ZEP -->|bind mount /data/processed| PROC
    ZEP <-->|bind mount /notebook| NB
    SPARKCOPY --> VOL
    VOL -->|read-only /opt/spark| ZEP
    PROC --> PY --> PBI
```

---

## 2. Docker Services

### 2.1 `spark-distribution` (`grouph-spark-copy`)

| Setting | Value |
|---|---|
| Image | `apache/spark:3.5.10` |
| Container name | `grouph-spark-copy` |
| User | `0:0` (root, required to write to the named volume) |
| Entrypoint | `/bin/bash -c` |
| Restart policy | `no` (one-shot initialisation task) |

**Purpose:** Copies `/opt/spark` into the persistent named volume `bigdataproject_spark_distribution` on first run and verifies the `spark-submit` binary and version. On subsequent runs it detects the existing distribution and exits successfully. The Zeppelin service waits for this task via `depends_on: condition: service_completed_successfully`.

### 2.2 `zeppelin` (`grouph-zeppelin`)

| Setting | Value |
|---|---|
| Image | `apache/zeppelin:0.12.1` |
| Container name | `grouph-zeppelin` |
| User | `0:0` (root, ensures write access to the Windows bind-mounted notebook directory) |
| Restart policy | `unless-stopped` |
| Ports | `8080:8080` (Zeppelin web UI/API), `4040:4040` (Spark UI) |
| Memory limit | `4096m` |
| CPU limit | `3.0` |
| `SPARK_HOME` | `/opt/spark` |
| `SPARK_CONF_DIR` | `/config` |
| `ZEPPELIN_NOTEBOOK_DIR` | `/notebook` |
| `ZEPPELIN_LOG_DIR` | `/tmp/zeppelin-logs` (writable directory inside container) |

**Resource tuning notes:**
- The initial `mem_limit` of `2500m` caused the `%pyspark` interpreter process to be killed during Spark session startup. Increasing the limit to `4096m` and setting `spark.driver.memory=1536m` resolved the crash.
- `ZEPPELIN_LOG_DIR` was moved from the bind-mounted `logs/` directory to `/tmp/zeppelin-logs` because Windows bind-mount permissions caused Zeppelin startup failures.
- Running Zeppelin as `"0:0"` resolves write-permission errors when the notebook directory is mounted from Windows.

---

## 3. Volume Mounts

| Host path | Container path | Mode | Purpose |
|---|---|---|---|
| `spark_distribution` (Docker volume) | `/opt/spark` | read-only | Spark 3.5.10 binaries copied by `grouph-spark-copy` |
| `./config/spark-defaults.conf` | `/config/spark-defaults.conf` | read-only | Spark runtime configuration |
| `./dataset/raw` | `/data/raw` | read-write | Raw CSV datasets read by notebooks |
| `./dataset/processed` | `/data/processed` | read-write | Parquet stores and CSV BI exports written by notebooks |
| `./notebooks` | `/notebook` | read-write | Zeppelin notebook storage (`.zpln` files) |
| `./logs` | `/logs` | read-write | Host log directory (reserved) |

---

## 4. Spark Configuration (`config/spark-defaults.conf`)

| Property | Value | Rationale |
|---|---|---|
| `spark.master` | `local[*]` | Single-host container environment; uses all available cores |
| `spark.app.name` | `Job Market TechSkills Analysis` | Application name in Spark UI |
| `spark.driver.memory` | `1536m` | Balanced against 4096 MB container limit and Zeppelin JVM overhead |
| `spark.sql.shuffle.partitions` | `8` | Matches limited container CPU allocation; reduces small-task overhead |
| `spark.sql.adaptive.enabled` | `true` | Adaptive Query Execution optimises join/aggregation plans |
| `spark.serializer` | `org.apache.spark.serializer.KryoSerializer` | Faster serialization for Spark workloads |

---

## 5. End-to-End Data Flow

```
Raw CSVs (/data/raw)
   ├── data_jobs.csv (785,741 rows, 17 columns)
   ├── Top 1000 technology companies.csv (1,000 rows, 7 columns)
   ├── Wellfound_Final.csv (11,420 rows, 8 meaningful columns)
   └── github_tech_repos.csv (108 repositories, 8 columns; supplementary API sample)
        │
        ▼
Week 2 — Ingestion & Validation (Zeppelin notebook 01)
   ├── Schema inference and row counts
   ├── Reference datasets → Parquet (/data/processed/companies_ref, wellfound_ref)
   └── Validation of source structure and column quality
        │
        ▼
Week 3 — Cleaning, Transformation & EDA (Zeppelin notebook 02)
   ├── Missing-value profiling across 17 columns
   ├── Deduplication (785,741 → 785,640 records)
   ├── Salary annualisation/hourly conversion + reliability filter ($15k–$600k)
   ├── Clean Parquet store (/data/processed/jobs_clean, Snappy, 4 partitions)
   └── EDA exports (job titles, locations, work arrangement, monthly trends, salary records)
        │
        ▼
Week 4 — NLP Skill Extraction & BI Export (Zeppelin notebook 03)
   ├── Parsing job_skills list strings into normalised skill tokens
   ├── Taxonomy: Programming Language, Framework/Library, Database, Cloud/BI/Dev Tool, Other
   ├── Aggregated demand + average salary per skill (252 unique skills)
   ├── Top-10 skills per job category
   └── Executive KPI summary + Power BI CSV exports
        │
        ▼
Week 5 — Machine Learning & Recommendations (Zeppelin notebook 04)
   ├── Feature engineering on 32,660 reliable salary records
   ├── Spark MLlib: Linear Regression, Decision Tree, Random Forest
   ├── Evaluation: MAE, MSE, RMSE, R²
   └── Scenario-based future skill uplift predictions
        │
        ▼
Week 6 — Power BI Integration, Documentation & Reporting
   ├── Power BI datasets (/power_bi/datasets)
   ├── High-resolution dashboard visuals (/power_bi/dashboards/charts)
   ├── Star schema, DAX measures and dashboard specification
   ├── Academic reports (DOCX/PDF) and final presentation (PPTX/PDF)
   └── scikit-learn cross-check (/analysis/machine_learning)
```

---

## 6. Repository Structure

```
C:\BigDataProject\
├── analysis\                     # Notebook builders, Zeppelin runner, GitHub collector,
│   └── machine_learning\         #   Power BI asset generator, scikit-learn cross-check
├── config\
│   └── spark-defaults.conf
├── dataset\
│   ├── raw\                      # Source CSVs (git-ignored)
│   └── processed\                # Parquet stores and bi_exports CSVs (git-ignored)
├── documentation\                # Architecture, data dictionary, technical docs, PDF helpers
├── logs\                         # Log directory
├── notebooks\                    # Executed Zeppelin notebooks (.zpln exports)
├── power_bi\
│   ├── datasets\                 # Validated CSVs + dimension tables for Power BI
│   ├── dashboards\charts\        # High-resolution chart PNGs
│   └── documentation\            # Dashboard specification, star schema, DAX measures
├── presentation\                 # Final 10-slide presentation (PPTX + PDF)
├── reports\                      # Week 1–6 reports and final report (DOCX + PDF)
├── docker-compose.yml
├── PROJECT_STATUS.md
└── README.md
```

---

## 7. Operating the Environment

1. Start Docker Desktop on Windows and wait for the engine to become ready.
2. From `C:\BigDataProject`, validate the Compose file: `docker compose config`.
3. Start the services: `docker compose up -d`.
4. Verify container health: `docker compose ps` (both services should be running/exited-successfully as designed).
5. Open Zeppelin at `http://localhost:8080` (REST API base: `http://localhost:8080/api`).
6. Execute notebooks through the UI or via the REST helper `analysis/zeppelin_runner.py`.
7. Stop the environment with `docker compose down` (keeps the persistent Spark volume and host datasets intact).

### Troubleshooting Reference

| Symptom | Cause | Resolution |
|---|---|---|
| Zeppelin exits at startup, log directory permission error | Windows bind-mounted log path not writable by container user | Set `ZEPPELIN_LOG_DIR=/tmp/zeppelin-logs` |
| Notebook rename/create returns permission error | Container user cannot write `/notebook` on Windows mount | Set `user: "0:0"` for the Zeppelin service |
| `%pyspark` interpreter crashes / exits during session start | Container memory limit too low for Zeppelin JVM + Spark driver | Raise `mem_limit` to `4096m`, set `spark.driver.memory=1536m` |
| Long notebook startup or connection reset | Zeppelin REST API not yet ready after restart | Retry with backoff (implemented in `zeppelin_runner.py`) |
| Docker CLI reports pipe not found | Docker Desktop engine is not running | Start Docker Desktop and re-run commands |
| Parquet output permission error | Left-over directory owned by another user | Remove/overwrite `/data/processed/<name>` with `mode("overwrite")` |
