# Power BI 4-Page Enterprise Dashboard Implementation Guide

**Project:** Job Market and Technology Skills Demand Analytics (Group H)  
**Canvas:** 16:9 (`1280 × 720`)  
**Theme File:** `power_bi/dashboards/GroupH_Enterprise_Theme.json` (`View → Themes → Browse for themes`)  
**Color Palette:** Primary `#14213D` | Secondary `#2563EB` | Accent `#14B8A6` | Background `#F5F7FA` | Cards `#FFFFFF` | Text `#1F2937`

---

## 1. Inspected Dataset Profile (`power_bi/datasets/`)

### Primary Skills Datasets
- **`cloud_tools_demand.csv`** (`24` rows, `0` missing values):
  - Columns: `skill` (Text), `skill_category` (Text), `mention_count` (Whole Number), `avg_salary_usd` (Currency / Decimal), `pct_of_all_jobs` (Decimal).
  - Verified totals: `1,152,733` total mentions, `24` unique skills, simple mean salary `$116,023.84`, mean job percentage `6.11%`, top skill `aws` (`145,377` mentions, `18.50%`).
- **`skills_demand.csv`** (`252` rows across 5 categories; `31` nulls in `avg_salary_usd` for rare skills without salary disclosures):
  - Verified totals: `3,660,080` total mentions, `252` unique skills, simple mean salary `$117,116.99`, mean job percentage `1.85%`, top skill `sql` (`384,822` mentions, `48.98%`).
  - *Recommendation:* Load `skills_demand.csv` as `Skills_Demand` for full multi-category analysis (or `cloud_tools_demand.csv` if focusing strictly on the 24 Cloud/BI/Dev tools). Both share the exact same 5-column schema!

### Machine Learning Datasets
- `sklearn_ml_comparison.csv` (3 models: Linear Regression, Decision Tree Regressor, Random Forest Regressor)
- `spark_ml_comparison.csv` (3 models evaluated in Spark MLlib)
- `ml_feature_importance.csv` (Top 20 Random Forest predictive features)
- `ml_future_recommendations.csv` (Counterfactual salary uplift predictions by role & added skill)

---

## 2. DAX Measures (Create in a `_Measures` Table)

Assume the active skills table is named `Skills_Demand` (replace with `cloud_tools_demand` if using only that file):

```dax
Total Skill Mentions =
SUM(Skills_Demand[mention_count])

Total Unique Skills =
DISTINCTCOUNT(Skills_Demand[skill])

Average Salary (USD) =
AVERAGEX(
    FILTER(Skills_Demand, NOT(ISBLANK(Skills_Demand[avg_salary_usd]))),
    Skills_Demand[avg_salary_usd]
)

Weighted Average Salary (USD) =
VAR ValidSkills =
    FILTER(Skills_Demand, NOT(ISBLANK(Skills_Demand[avg_salary_usd])) && Skills_Demand[mention_count] > 0)
RETURN
DIVIDE(
    SUMX(ValidSkills, Skills_Demand[avg_salary_usd] * Skills_Demand[mention_count]),
    SUMX(ValidSkills, Skills_Demand[mention_count]),
    BLANK()
)

Highest Skill Demand =
MAX(Skills_Demand[mention_count])

Highest-Demand Skill =
VAR TopSkill =
    TOPN(1, Skills_Demand, Skills_Demand[mention_count], DESC)
RETURN
MAXX(TopSkill, Skills_Demand[skill])

Average Job Percentage =
AVERAGE(Skills_Demand[pct_of_all_jobs])
```

**Mathematical Assumptions:**
- `Average Salary (USD)` computes the unweighted mean across skills that have non-null salary values (avoiding division bias from the 31 null rows in `skills_demand.csv`).
- `Weighted Average Salary (USD)` weights each skill's average salary by its `mention_count` so high-volume skills (`SQL`, `Python`, `AWS`) influence the aggregate proportionally to market demand.
- `Average Job Percentage` is the arithmetic mean of `pct_of_all_jobs` across the filtered skills (not a sum, because multiple skills co-occur in a single job posting).

---

## 3. Four-Page 16:9 Report Layout

### Page 1: Executive Overview
- **Header:** Title `"Job Market & Technology Skills Analytics"`, Subtitle `"Big Data Analytics and Machine Learning Insights"`, Page Navigator buttons, and `Reset Filters` button.
- **KPI Row (5 Rounded Cards):** `[Total Skill Mentions]`, `[Total Unique Skills]`, `[Average Salary (USD)]`, `[Highest-Demand Skill]`, `[Average Job Percentage]`.
- **Slicers:** `skill_category` (Dropdown/Tile) and `skill` (Searchable Dropdown).
- **Main Visuals:**
  - *Top 10 Most Demanded Technology Skills* (Clustered Bar Chart: Y=`skill`, X=`[Total Skill Mentions]`, Top N = 10 by `[Total Skill Mentions]`).
  - *Technology Skills Distribution* (Donut Chart: Legend=`skill_category`, Values=`[Total Skill Mentions]`).
  - *Average Salary by Skill* (Clustered Column Chart: X=`skill`, Y=`[Average Salary (USD)]`, Top N = 10).
  - *Technology Demand vs Salary* (Scatter Chart: X=`[Total Skill Mentions]`, Y=`[Average Salary (USD)]`, Details=`skill`, Legend=`skill_category`, Size=`pct_of_all_jobs`).

### Page 2: Technology Skills Demand Analysis
- **Slicers:** `skill_category`, `skill`, plus a Top N parameter/visual filter (Top 10 / Top 20).
- **Visuals:**
  - *Top 10 / Top 20 Demanded Skills* (Horizontal Bar Chart sorted descending by `mention_count`).
  - *Skill Mentions by Category* (Clustered Column Chart: X=`skill_category`, Y=`[Total Skill Mentions]`).
  - *Skill Demand Ranking & Job Percentage Table* (Table: `skill`, `skill_category`, `mention_count`, `pct_of_all_jobs`, `avg_salary_usd` with data bars on `mention_count`).
  - *Skill Demand Distribution* (Treemap: Group=`skill_category`, Details=`skill`, Values=`mention_count`).

### Page 3: Salary and Market Analysis
- **Formatting:** Format all salary fields & measures as `$#,##0` (USD).
- **Visuals:**
  - *Highest-Paying Technology Skills* (Horizontal Bar Chart: Top 15 skills by `[Average Salary (USD)]`, filtered to `mention_count >= 1000` to avoid rare-skill noise).
  - *Salary Comparison by Category* (Clustered Column Chart: X=`skill_category`, Y=`[Average Salary (USD)]` and `[Weighted Average Salary (USD)]`).
  - *High-Demand vs High-Salary Quadrant* (Scatter Plot: X=`pct_of_all_jobs`, Y=`[Average Salary (USD)]`, Details=`skill`, Legend=`skill_category`, with constant average reference lines on both axes).

### Page 4: Machine Learning Insights
- **Data Sources:** `sklearn_ml_comparison.csv`, `spark_ml_comparison.csv`, `ml_feature_importance.csv`, `ml_future_recommendations.csv`.
- **KPI Cards:** Best Model (`Random Forest Regressor`), Best Test $R^2$ (`0.2678`), Best Test RMSE (`$41,869.10`), Best Test MAE (`$30,932.34`).
- **Visuals:**
  - *Model Performance Comparison* (Clustered Column Chart: X=`Model`, Y=`RMSE` and `MAE`, Legend=`Engine` or Table showing `MAE`, `MSE`, `RMSE`, `R2`).
  - *Top 10 Predictive Features* (Horizontal Bar Chart: Y=`feature`, X=`importance_pct` from `ml_feature_importance.csv`).
  - *ML Future Skill Recommendations (Predicted Uplift)* (Clustered Column Chart: X=`job_title_short`, Legend=`added_skill`, Y=`estimated_uplift_usd` from `ml_future_recommendations.csv`).
  - *Prediction Scenario Table* (`job_title_short`, `added_skill`, `baseline_salary_usd`, `predicted_salary_usd`, `estimated_uplift_usd`).

---

## 4. Interactive Features Checklist
- **Page Navigation:** `Insert → Buttons → Navigator → Page navigator` across the top header.
- **Reset Filters:** Clear all slicers → create a Bookmark named `Reset Filters` (Data checked) → attach to a `Reset Filters` button on every page.
- **Tooltips:** Create a hidden Tooltip page (`Canvas settings → Type: Tooltip`) showing `skill`, `skill_category`, `mention_count`, `pct_of_all_jobs`, and `avg_salary_usd`, and assign it to the Bar and Scatter charts.
- **Drill-Through:** Add `skill_category` to the Drill-through well on Page 2 and Page 3 so users can right-click any category in Page 1 and drill through.
