# Star Schema, Relationships & DAX Measures — Group H Power BI Model

**Project:** Job Market and Tech Skills Demand Analysis Using Big Data Analytics and Machine Learning

---

## 1. Star Schema Diagram

```
                         ┌─────────────────────────────┐
                         │        dim_job_title        │
                         ├─────────────────────────────┤
                         │ job_title_key (PK)          │
                         │ job_title_short             │
                         └──────────────┬──────────────┘
                                        │ 1
                                        │
                                        │ *
┌──────────────────┐          ┌─────────┴──────────────────────────────┐          ┌──────────────────┐
│   dim_country    │ 1      * │           salary_records               │ *      1 │     dim_date     │
├──────────────────┤──────────┤   (central salary fact table)          ├──────────┤──────────────────┤
│ country_key (PK) │          │ job_title_short                        │          │ date_key (PK)    │
│ job_country      │          │ job_country                            │          │ posted_month     │
└──────────────────┘          │ job_schedule_type                      │          │ year             │
                              │ job_work_from_home                     │          │ month            │
                              │ job_no_degree_mention                  │          │ month_name       │
                              │ salary_annual_usd                      │          └────────┬─────────┘
                              └────────────────────────────────────────┘                   │ 1
                                                                                           │ *
                                                                                  ┌────────┴─────────────┐
                                                                                  │  monthly_job_trends  │
                                                                                  ├──────────────────────┤
                                                                                  │ posted_month         │
                                                                                  │ job_count            │
                                                                                  └──────────────────────┘

Conformed dimensions shared with aggregate facts:
  job_title_short ──► job_title_distribution, skills_by_job_category, ml_future_recommendations
  job_country     ──► location_analysis
  skill           ──► skills_demand, programming_languages, frameworks_demand,
                      database_demand, cloud_tools_demand
```

**Relationship table (Power BI Model View):**

| From (many side) | To (one side) | Cardinality | Cross-filter |
|---|---|---|---|
| `salary_records[job_title_short]` | `dim_job_title[job_title_short]` | Many-to-one | Single |
| `salary_records[job_country]` | `dim_country[job_country]` | Many-to-one | Single |
| `monthly_job_trends[posted_month]` | `dim_date[posted_month]` | Many-to-one | Single |
| `skills_by_job_category[job_title_short]` | `dim_job_title[job_title_short]` | Many-to-one | Single |
| `skills_by_job_category[skill]` | `skills_demand[skill]` | Many-to-one | Single (optional; avoids duplication) |
| `ml_future_recommendations[job_title_short]` | `dim_job_title[job_title_short]` | Many-to-one | Single (inactive if separate page) |

**Notes:**
- `salary_records` is the central fact table at record grain. Aggregate tables (`job_title_distribution`, `location_analysis`, `experience_analysis`) are pre-aggregated Spark exports used for fast chart rendering and can remain unrelated (disconnected) or be used independently; avoid adding duplicate relationships that create ambiguous filter paths.
- `skills_demand` and its category subsets are subsets of the same fact; use either the combined table with a `skill_category` slicer or individual category tables on separate visuals — do not sum both simultaneously.
- `spark_ml_comparison`, `job_market_overview`, and GitHub tables are standalone tables.
- The future skill demand forecast tables (`ml_future_demand_skills`, `ml_skill_demand_forecast`, `ml_skill_forecast_metrics`) are standalone tables; `ml_future_demand_skills[skill]` may optionally join `skills_demand[skill]` (many-to-one, single direction) if you want salary context alongside forecast demand, but it is not required for the Page 5 visuals.

---

## 2. DAX Measures

Create a dedicated measures table (Home → Enter Data → name `_Measures`) and add the following measures.

### 2.1 Executive KPI Measures

```dax
Total Job Postings =
SUM ( 'job_title_distribution'[job_count] )
```

*Expected value: 785,640.*

```dax
Total Job Postings (Overview) =
MAX ( 'job_market_overview'[total_job_postings] )
```

```dax
Unique Companies =
MAX ( 'job_market_overview'[unique_companies] )
```

*Expected value: 139,984.*

```dax
Unique Countries =
MAX ( 'job_market_overview'[unique_countries] )
```

*Expected value: 161.*

```dax
Remote Jobs =
MAX ( 'job_market_overview'[remote_jobs] )
```

```dax
Remote Job % =
DIVIDE ( [Remote Jobs], [Total Job Postings (Overview)] )
```

*Formatted as percentage; expected 8.85%.*

```dax
Remote Job % (Overview) =
MAX ( 'job_market_overview'[remote_job_pct] ) / 100
```

```dax
Overall Avg Salary =
MAX ( 'job_market_overview'[overall_avg_salary_usd] )
```

*Expected value: $114,879.05.*

```dax
Unique Skills =
MAX ( 'job_market_overview'[unique_technical_skills] )
```

*Expected value: 252.*

```dax
Top Skill =
MAX ( 'job_market_overview'[top_demanded_skill] )
```

```dax
Top Skill Mentions =
MAX ( 'job_market_overview'[top_skill_mentions] )
```

*Expected value: 384,822.*

### 2.2 Salary Fact Measures

```dax
Salary Records =
COUNTROWS ( 'salary_records' )
```

*Expected value: 32,660.*

```dax
Avg Annual Salary =
AVERAGE ( 'salary_records'[salary_annual_usd] )
```

```dax
Median Annual Salary =
MEDIAN ( 'salary_records'[salary_annual_usd] )
```

```dax
Salary Std Dev =
STDEV.S ( 'salary_records'[salary_annual_usd] )
```

```dax
Min Annual Salary =
MIN ( 'salary_records'[salary_annual_usd] )
```

```dax
Max Annual Salary =
MAX ( 'salary_records'[salary_annual_usd] )
```

```dax
Remote Share (Salary Sample) =
DIVIDE (
    CALCULATE ( [Salary Records], 'salary_records'[job_work_from_home] = TRUE ),
    [Salary Records]
)
```

```dax
No-Degree Share (Salary Sample) =
DIVIDE (
    CALCULATE ( [Salary Records], 'salary_records'[job_no_degree_mention] = TRUE ),
    [Salary Records]
)
```

### 2.3 Skill Demand Measures

```dax
Total Skill Mentions =
SUM ( 'skills_demand'[mention_count] )
```

```dax
Skill Mention % of Jobs =
DIVIDE ( SUM ( 'skills_demand'[mention_count] ), [Total Job Postings] )
```

```dax
Avg Salary for Skill =
AVERAGE ( 'skills_demand'[avg_salary_usd] )
```

```dax
Distinct Skills =
DISTINCTCOUNT ( 'skills_demand'[skill] )
```

```dax
Top N Skill Mentions =
IF (
    ISFILTERED ( 'skills_demand'[skill] ),
    SUM ( 'skills_demand'[mention_count] ),
    BLANK ()
)
```

### 2.4 Job Market / Location / Experience Measures

```dax
Role Job Count =
SUM ( 'job_title_distribution'[job_count] )
```

```dax
Role Avg Salary =
AVERAGE ( 'job_title_distribution'[avg_salary_usd] )
```

```dax
Postings Weighted Avg Salary =
DIVIDE (
    SUMX ( 'job_title_distribution', 'job_title_distribution'[job_count] * 'job_title_distribution'[avg_salary_usd] ),
    SUM ( 'job_title_distribution'[job_count] )
)
```

```dax
Country Share of Jobs =
DIVIDE (
    SUM ( 'location_analysis'[job_count] ),
    CALCULATE ( SUM ( 'location_analysis'[job_count] ), ALL ( 'location_analysis' ) )
)
```

```dax
Remote Salary Premium % =
VAR OnsiteAvg =
    CALCULATE (
        AVERAGE ( 'experience_analysis'[avg_salary_usd] ),
        'experience_analysis'[job_schedule_type] = "Full-time",
        'experience_analysis'[job_work_from_home] = FALSE,
        'experience_analysis'[job_no_degree_mention] = FALSE
    )
VAR RemoteAvg =
    CALCULATE (
        AVERAGE ( 'experience_analysis'[avg_salary_usd] ),
        'experience_analysis'[job_schedule_type] = "Full-time",
        'experience_analysis'[job_work_from_home] = TRUE,
        'experience_analysis'[job_no_degree_mention] = FALSE
    )
RETURN DIVIDE ( RemoteAvg - OnsiteAvg, OnsiteAvg )
```

```dax
Monthly Job Count =
SUM ( 'monthly_job_trends'[job_count] )
```

```dax
Month-over-Month Growth % =
VAR CurrentMonth = MAX ( 'dim_date'[month] )
VAR CurrentCount =
    CALCULATE ( [Monthly Job Count], 'dim_date'[month] = CurrentMonth )
VAR PreviousCount =
    CALCULATE ( [Monthly Job Count], 'dim_date'[month] = CurrentMonth - 1 )
RETURN DIVIDE ( CurrentCount - PreviousCount, PreviousCount )
```

### 2.5 ML Measures

```dax
Best Model RMSE =
MIN ( 'spark_ml_comparison'[RMSE] )
```

```dax
Best Model R2 =
MAX ( 'spark_ml_comparison'[R2] )
```

```dax
Best Model =
VAR MinRMSE = MIN ( 'spark_ml_comparison'[RMSE] )
RETURN
    CALCULATE (
        SELECTEDVALUE ( 'spark_ml_comparison'[Model] ),
        'spark_ml_comparison'[RMSE] = MinRMSE
    )
```

```dax
RMSE vs Best =
AVERAGE ( 'spark_ml_comparison'[RMSE] ) - [Best Model RMSE]
```

```dax
Avg Salary Uplift =
AVERAGE ( 'ml_future_recommendations'[estimated_uplift_usd] )
```

```dax
Max Salary Uplift =
MAX ( 'ml_future_recommendations'[estimated_uplift_usd] )
```

```dax
Positive Uplift Scenarios =
COUNTROWS (
    FILTER ( 'ml_future_recommendations', 'ml_future_recommendations'[estimated_uplift_usd] > 0 )
)
```

```dax
Top Recommendation =
VAR TopRow =
    TOPN ( 1, 'ml_future_recommendations', 'ml_future_recommendations'[estimated_uplift_usd], DESC )
RETURN
    CONCATENATEX ( TopRow, 'ml_future_recommendations'[job_title_short] & " + " & UPPER ( 'ml_future_recommendations'[added_skill] ) & " (+$" & FORMAT ( 'ml_future_recommendations'[estimated_uplift_usd], "#,##0" ) & ")", " | " )
```

### 2.5b Future Skill Demand Forecast Measures (H1 2024)

```dax
Top Forecast Skill =
VAR TopRow =
    TOPN ( 1, 'ml_future_demand_skills', 'ml_future_demand_skills'[forecast_share_h1_2024_pct], DESC )
RETURN
    CONCATENATEX ( TopRow, 'ml_future_demand_skills'[skill] )
```

```dax
Recommended Future Skills =
CALCULATE (
    COUNTROWS ( 'ml_future_demand_skills' ),
    'ml_future_demand_skills'[recommended_top10] = "Yes"
)
```

```dax
Forecast Share (Recommended) =
CALCULATE (
    AVERAGE ( 'ml_future_demand_skills'[forecast_share_h1_2024_pct] ),
    'ml_future_demand_skills'[recommended_top10] = "Yes"
)
```

```dax
Forecast Share (Top Skill) =
VAR TopRow =
    TOPN ( 1, 'ml_future_demand_skills', 'ml_future_demand_skills'[forecast_share_h1_2024_pct], DESC )
RETURN
    MAXX ( TopRow, 'ml_future_demand_skills'[forecast_share_h1_2024_pct] )
```

```dax
Fastest-Rising Skill =
VAR TopRow =
    TOPN ( 1, 'ml_future_demand_skills', 'ml_future_demand_skills'[growth_rank], ASC )
RETURN
    CONCATENATEX ( TopRow, 'ml_future_demand_skills'[skill] )
```

```dax
Skills Forecast Rising =
CALCULATE (
    COUNTROWS ( 'ml_future_demand_skills' ),
    'ml_future_demand_skills'[trend_label] = "Rising"
)
```

```dax
Avg Forecast Growth % =
AVERAGE ( 'ml_future_demand_skills'[forecast_growth_pct] )
```

```dax
Forecast RMSE (Ridge) =
CALCULATE (
    MAX ( 'ml_skill_forecast_metrics'[RMSE] ),
    'ml_skill_forecast_metrics'[Model] = "Ridge Autoregression"
)
```

> Format `Forecast Share (Recommended)`, `Forecast Share (Top Skill)` and `Avg Forecast Growth %` as Percentage/Decimal with 2 decimals (`forecast_share_h1_2024_pct` and `forecast_growth_pct` are already in percent units, so show them as numbers with a `%` suffix or divide by 100 in a custom format). Format `Forecast RMSE (Ridge)` as Decimal with 4 decimals (unit: percentage points of posting share).

### 2.6 GitHub Supplementary Measures

```dax
GitHub Repositories =
COUNTROWS ( 'github_tech_repos' )
```

```dax
GitHub Total Stars =
SUM ( 'github_tech_repos'[stars] )
```

```dax
GitHub Total Forks =
SUM ( 'github_tech_repos'[forks] )
```

```dax
GitHub Avg Stars per Repo =
DIVIDE ( [GitHub Total Stars], [GitHub Repositories] )
```

```dax
GitHub Open Issues =
SUM ( 'github_tech_repos'[open_issues] )
```

---

## 3. Formatting & Conditional Formatting Guidance

- Format `Avg Annual Salary`, `Role Avg Salary`, `Avg Salary Uplift`, `Max Salary Uplift`, `MAE`, `RMSE` as **Currency (USD, 2 decimals)**; format `Remote Job %` and `Remote Salary Premium %` as **Percentage (2 decimals)**.
- On the recommendation matrix, apply **diverging conditional formatting** to `estimated_uplift_usd` with a red–yellow–green scale centred at 0 (negative = red, positive = green).
- On the skills heatmap, use a sequential **YlGnBu** gradient based on `mention_count`.
- On KPI cards, colour positive metrics in navy and highlight the top skill card in teal.
- Add a constant reference line at $114,879 on salary visuals to compare roles against the overall market average.

---

## 4. Validation Reference Values

| Metric | Value |
|---|---|
| Clean job postings | 785,640 |
| Duplicates removed | 101 |
| Reliable salary records | 32,660 (4.16%) |
| Unique companies | 139,984 |
| Unique countries | 161 |
| Remote jobs | 69,537 (8.85%) |
| Overall average annual salary | $114,879.05 |
| Unique technical skills | 252 |
| Top skill | sql — 384,822 mentions (48.98%) |
| Best ML model | Random Forest Regressor |
| Best RMSE / R² | $41,318.72 / 0.2508 |
| Max predicted uplift | +$18,280.21 (Data Analyst + Spark) |
| GitHub repositories sampled | 108 |
| Future-demand skill forecast model | Ridge Autoregression (alpha = 3.0), 150 eligible skills, 9 features |
| Forecast holdout (Oct–Dec 2023) | MAE 0.0813 pp, RMSE 0.1456 pp, R² 0.9994, Spearman 0.9967, top-10 overlap 10/10 |
| Top future-demand skill (H1 2024) | python — 46.23% forecast share |
| Top 10 recommended future-demand skills | python, sql, aws, azure, r, excel, tableau, spark, power bi, java |
| Fastest-rising established skill | qlik (+9.24% forecast growth vs Q4 2023) |
| Skills forecast rising / stable / declining | 23 / 49 / 78 (of 150 eligible skills) |
