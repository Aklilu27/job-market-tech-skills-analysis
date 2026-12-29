# Technical & System Architecture Documentation — Group H

## 1. Docker & Container Architecture
- **Compose File:** `docker-compose.yml`
- **Services:**
  - `spark-distribution` (`grouph-spark-copy`, image `apache/spark:3.5.10`): Initializes `/spark-dist` inside persistent volume `bigdataproject_spark_distribution`.
  - `zeppelin` (`grouph-zeppelin`, image `apache/zeppelin:0.12.1`, `user: "0:0"`, `mem_limit: 4096m`, `cpus: 3.0`): Runs Apache Zeppelin UI on port `8080` and Spark Web UI on port `4040`.
- **Spark Configuration (`config/spark-defaults.conf`):**
  - `spark.master local[*]`
  - `spark.driver.memory 1536m`
  - `spark.sql.shuffle.partitions 8`
  - `spark.sql.adaptive.enabled true`
  - `spark.serializer org.apache.spark.serializer.KryoSerializer`

## 2. Executed Apache Zeppelin Notebooks (`notebooks/`)
1. `01_Week2_Data_Ingestion_and_Validation_2NA1GG72X.zpln`: Ingests `data_jobs.csv` (785,741 rows), `Top 1000 technology companies.csv` (1,000 rows), and `Wellfound_Final.csv` (11,420 rows, 8-column explicit schema) and writes `companies_ref` and `wellfound_ref` Parquet.
2. `02_Week3_Cleaning_Transformation_and_EDA_2NCNPTSPQ.zpln`: Profiles missing values, removes 101 duplicates (`785,640` clean records), normalizes annualized USD salaries (`32,660` reliable records), writes `/data/processed/jobs_clean` (Snappy Parquet), and exports EDA tables.
3. `03_Week4_NLP_Skills_and_BI_Export_2NCTCD2JV.zpln`: Extracts and categorizes `252` unique technical skills across Programming Languages, Frameworks/Libraries, Databases, and Cloud/BI/Dev Tools, and exports Power BI CSVs.
4. `04_Week5_Machine_Learning_and_Recommendations_2NA7V318V.zpln`: Trains and evaluates Spark MLlib Linear Regression, Decision Tree, and Random Forest regressors, and simulates counterfactual skill additions for salary uplift recommendations.

## 3. Supporting Python Scripts (`analysis/`, `power_bi/`, `documentation/`, `presentation/`)
- `analysis/machine_learning/sklearn_salary_models.py`: Scikit-learn regression benchmark & feature importance export.
- `analysis/machine_learning/forecast_skill_demand.py`: Pooled Ridge autoregression forecasting monthly skill-demand shares for Jan–Jun 2024 (150 eligible skills, holdout Oct–Dec 2023); exports `ml_future_demand_skills.csv`, `ml_skill_demand_forecast.csv`, `ml_skill_forecast_metrics.csv` and chart `07_ml_future_skill_demand_forecast.png`.
- `analysis/nlp/nltk_skills_validation.py`: NLTK job title tokenization & frequency validation.
- `power_bi/dashboards/generate_bi_charts.py`: Generates 6 high-resolution Power BI & ML dashboard PNGs.
- `documentation/generate_all_reports.py`: Generates `Week_1_Report` through `Week_6_Report` and `Final_Project_Report` in both `.docx` and `.pdf` with zero source code.
- `presentation/generate_presentation.py`: Generates the 10-slide `GroupH_Final_Presentation.pptx` and `.pdf`.
