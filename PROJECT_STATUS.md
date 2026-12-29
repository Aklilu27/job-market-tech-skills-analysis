# Project Status — Group H

**Project Title:** Job Market and Tech Skills Demand Analysis Using Big Data Analytics and Machine Learning  
**University:** Arba Minch University — Institute of Technology, Faculty of Computing and Software Engineering  
**Course:** Big Data Analytics & Business Intelligence (Section A, Group H)  
**Instructor:** Mr. Anteneh  
**Status Date:** December 19, 2026  
**Overall Status:** **COMPLETE** — all planned deliverables generated and verified.

---

## 1. Completed Components

### 1.1 Environment & Infrastructure
- **Docker Compose stack** (`docker-compose.yml`):
  - `grouph-spark-copy` (`apache/spark:3.5.10`) populates the persistent named volume `bigdataproject_spark_distribution`.
  - `grouph-zeppelin` (`apache/zeppelin:0.12.1`) runs on ports `8080` (UI/REST) and `4040` (Spark UI), `mem_limit: 4096m`, `cpus: 3.0`, `user: "0:0"`, with container-local log directory `/tmp/zeppelin-logs`.
  - Bind mounts verified for `/data/raw`, `/data/processed`, `/notebook`, and `/config/spark-defaults.conf`.
- **Spark configuration** (`config/spark-defaults.conf`): `spark.master=local[*]`, `spark.driver.memory=1536m`, `spark.sql.shuffle.partitions=8`, AQE enabled, `KryoSerializer`.
- **Apache Zeppelin 0.12.1 API**: health/version verified; notebooks created, renamed, and executed paragraph-by-paragraph through the REST API with retry logic (`analysis/zeppelin_runner.py`).

### 1.2 Raw and Supplementary Data (`dataset/raw/`)
| Dataset | Rows | Notes |
|---|---|---|
| `data_jobs.csv` | 785,741 | 17 columns, 220.44 MB |
| `Top 1000 technology companies.csv` | 1,000 | 7 columns |
| `Wellfound_Final.csv` | 11,420 | 8 meaningful columns (raw header has 16,383 trailing empty fields) |
| `github_tech_repos.csv` | 108 | Collected via GitHub REST API across 4 topic queries (supplementary ecosystem sample) |

### 1.3 Processed Data (`dataset/processed/`)
- `jobs_clean/` — Snappy Parquet, **785,640 rows × 21 columns** (101 duplicates removed; salary annualised and reliability-filtered to $15,000–$600,000; **32,660** reliable salary records = 4.16%).
- `companies_ref/` — 1,000 rows; `wellfound_ref/` — 11,420 rows.
- `bi_exports/` — **14 validated CSV tables**.

### 1.4 Executed Apache Zeppelin Notebooks (`notebooks/`)
All paragraphs `FINISHED` with verified outputs:
1. `01_Week2_Data_Ingestion_and_Validation_2NA1GG72X.zpln` — 3 paragraphs (ingestion, schema validation, reference Parquet stores).
2. `02_Week3_Cleaning_Transformation_and_EDA_2NCNPTSPQ.zpln` — 3 paragraphs (data quality, cleaning/dedup/salary normalisation/Parquet, EDA exports).
3. `03_Week4_NLP_Skills_and_BI_Export_2NCTCD2JV.zpln` — 3 paragraphs (NLP skill extraction → 252 skills, role-level demand, executive KPI summary + BI export).
4. `04_Week5_Machine_Learning_and_Recommendations_2NA7V318V.zpln` — 3 paragraphs (feature engineering, Spark MLlib model comparison, 30 future skill scenarios).

### 1.5 Machine Learning (`analysis/machine_learning/`)
- **Spark MLlib evaluation** (26,324 train / 6,336 test, seed 42):
  - Linear Regression: MAE $31,197.55, MSE 1,746,768,641.46, RMSE $41,794.36, R² 0.2334
  - Decision Tree Regressor: MAE $31,597.25, MSE 1,807,038,310.94, RMSE $42,509.27, R² 0.2070
  - **Random Forest Regressor (best): MAE $30,808.58, MSE 1,707,236,535.87, RMSE $41,318.72, R² 0.2508**
- **Independent scikit-learn cross-check** (`analysis/machine_learning/train_salary_models.py`): same ranking (Random Forest best: MAE $31,532.63, RMSE $42,481.42, R² 0.2462); feature importance exported.
- **Future salary recommendations** (`ml_future_recommendations.csv`, 30 scenarios): Spark gives the largest predicted uplift for every evaluated role — Data Analyst +$18,280.21 (largest), Machine Learning Engineer +$13,490.86, Software Engineer +$13,407.16, Data Scientist +$12,102.50, Data Engineer +$10,789.03; Python is second-best across roles.
- **Future skill demand forecast** (`analysis/machine_learning/forecast_skill_demand.py`, new): pooled **Ridge autoregression** on monthly skill-mention shares of the 150 eligible skills (mean share ≥ 0.10%, 99.4% of mentions), trained on Mar–Dec 2023 origins and rolled forward for **Jan–Jun 2024**.
  - Holdout Oct–Dec 2023: Ridge MAE **0.0813 pp**, RMSE **0.1456 pp**, R² 0.9994, Spearman 0.9967, **top-10 overlap 10/10** (vs naive persistence MAE 0.0746 pp, 3-month moving average 0.1146, linear trend 0.1204, Random Forest 0.2358). Ridge is retained for calibrated multi-month forecasts and beats the trend/moving-average/RF alternatives; naive persistence has a marginally lower 1-month MAE because skill shares are highly persistent.
  - **Top 10 recommended future-demand skills (H1 2024):** python (46.23%), sql (45.91%), aws (17.71%), azure (16.21%), r (15.11%), excel (14.97%), tableau (14.89%), spark (13.49%), power bi (11.98%), java (10.15%).
  - **Fastest-rising established skills:** qlik +9.24%, visio +7.52%, sas +3.74%, cassandra +3.61%, kafka +3.58%, splunk +3.27%, powerpoint +3.18%, hadoop +3.14% (forecast share ≥ 0.5%).
  - Outputs: `ml_future_demand_skills.csv` (150 skills), `ml_skill_demand_forecast.csv` (top 10 × 18 months actual+forecast), `ml_skill_forecast_metrics.csv` (backtest), chart `07_ml_future_skill_demand_forecast.png`.

### 1.6 Power BI Package (`power_bi/`)
- `datasets/` — **26 validated CSV tables** (14 pipeline exports + 3 dimension tables `dim_job_title`, `dim_country`, `dim_date` + 3 GitHub tables + 3 ML/NLP tables `sklearn_ml_comparison`, `ml_feature_importance`, `nltk_title_tokens` + 3 skill-demand forecast tables `ml_future_demand_skills`, `ml_skill_demand_forecast`, `ml_skill_forecast_metrics`).
- `dashboards/charts/` — **7 high-resolution visuals** (200 DPI): dashboard panels `01`–`06` plus `07_ml_future_skill_demand_forecast.png` (new).
- `documentation/PowerBI_Dashboard_Specification.md` — six-page dashboard specification (Executive Overview; Job Market & Compensation; Skill Demand Analysis; NLP Skill Taxonomy Explorer; Machine Learning & Predictions; GitHub Technology Trends).
- `documentation/Star_Schema_and_DAX_Measures.md` — star schema, relationships, full DAX measure library and validation reference values.

### 1.7 Technical Documentation (`documentation/`)
- `Docker_and_Architecture.md` — architecture, services, tuning notes, mounts, data flow, troubleshooting.
- `Data_Dictionary.md` — all raw, processed, export and star-schema definitions with data quality notes.
- `Technical_Documentation.md` — end-to-end methodology, results, QA, limitations, reproducibility.
- `pdf_utils.py` — DOCX/PPTX to PDF conversion via Microsoft Office COM (with field and TOC updates).

### 1.8 Academic Reports (`reports/`)
All available in both DOCX and PDF; **zero source code in Week 2–6 and Final reports**:
| Report | Pages |
|---|---|
| `Week_1_Report.docx` / `.pdf` | 8 |
| `Week_2_Report.docx` / `.pdf` | 5 |
| `Week_3_Report.docx` / `.pdf` | 8 |
| `Week_4_Report.docx` / `.pdf` | 12 |
| `Week_5_Report.docx` / `.pdf` | 8 |
| `Week_6_Report.docx` / `.pdf` | 7 |
| `Final_Project_Report.docx` / `.pdf` (with updated Table of Contents) | 25 |

### 1.9 Final Presentation (`presentation/`)
- `GroupH_Final_Presentation.pptx` and `.pdf` — 10 slides with speaker notes, AMU branding, charts, ML results, recommendations and deliverables inventory.
- Slide visuals rendered and reviewed at 1600×900 for layout quality.

---

## 2. Incomplete / Pending Items
- **Interactive `.pbix` file:** Power BI Desktop is a Windows GUI application; the project delivers all validated datasets, visual reference images, star schema, DAX measures and a complete build specification. Opening in Power BI Desktop and publishing to Power BI Service remains a manual step for the team.
- **Optional enhancements (future work):** refresh data beyond the 2023 posting window (the Jan–Jun 2024 skill-demand forecast is extrapolated from 2023 only and should be re-run when 2024 postings are available), enrich features (experience, industry, cost-of-living), transformer-based skill extraction, hyperparameter tuning, and per-role future-demand forecasting.

---

## 3. Verification Summary
- Notebooks: all 12 paragraphs across 4 notebooks executed successfully.
- Data reconciliation: 785,741 raw − 101 duplicates = 785,640 clean; 32,660 reliable salary records.
- BI exports: 14 CSVs populated; Power BI folder 26 CSVs; 7 chart PNGs present.
- ML: Spark MLlib vs scikit-learn ranking consistent (Random Forest best); future skill-demand forecast Ridge RMSE 0.1456 pp with 10/10 top-10 holdout overlap.
- Reports/presentation: 7 DOCX + 7 PDF reports and PPTX + PDF deck generated; Word/PowerPoint COM conversions verified.
- GitHub supplementary data: 108 repositories collected and exported; kept separate from employer-demand metrics.

---

## 4. Key Reproducibility Scripts (`analysis/`)
- `zeppelin_runner.py`, `build_and_run_week2_notebook.py` … `build_and_run_week5_notebook.py`
- `collect_github_data.py`
- `build_powerbi_assets.py`
- `machine_learning/train_salary_models.py`, `machine_learning/sklearn_salary_models.py`
- `machine_learning/forecast_skill_demand.py` (future skill demand forecast, H1 2024)
- `build_reports.py` (+ `report_helpers.py`, `report_data.py`, `reports_week1_3.py`, `reports_week4_6.py`, `report_final.py`)
- `build_presentation.py`
