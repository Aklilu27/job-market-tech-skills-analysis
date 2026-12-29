# Step-by-Step Build Guide — Page 1: Executive Overview

**Project:** Job Market and Tech Skills Demand Analysis — Group H, Section A  
**Target:** `power_bi\GroupH_Job_Market_Dashboard.pbix` → report page **Executive Overview**  
**Reference image:** `power_bi\dashboards\charts\14_executive_dashboard_overview.png`  
**Related docs:** `PowerBI_Dashboard_Specification.md`, `Star_Schema_and_DAX_Measures.md`

---

## Step 0 — Install Power BI Desktop (one time)

1. Open **Microsoft Store** → search **Power BI Desktop** → **Install**.
   - Alternative: download from https://www.microsoft.com/en-us/download/details.aspx?id=58494
2. Sign in is optional for building; you only need an account to publish to Power BI Service.
3. Launch **Power BI Desktop** from the Start menu.

---

## Step 1 — Load the 26 validated CSV tables

1. **Home → Get data → Text/CSV**.
2. Browse to `C:\BigDataProject\power_bi\datasets\`.
3. Select all 26 files (`Ctrl+A`) → **Open**.
4. Power BI shows a preview for each file. Keep **File Origin: 65001: Unicode (UTF-8)** and **Delimiter: Comma** → click **Load** for each.
   - If a dialog groups the files, confirm **Load** for each one.
   - Faster alternative: **Get data → Folder** → select the `datasets` folder → **Transform Data** → expand `Content` → **Close & Apply**.
5. Check the **Data** pane (right side): you should see table names matching the CSV names, e.g. `job_market_overview`, `job_title_distribution`, `salary_records`, `skills_demand`, `monthly_job_trends`, `cloud_tools_demand`, `dim_job_title`, `dim_country`, `dim_date`, etc.

### Data types to confirm (Transform Data → select column → Data Type)

| Table | Column | Type |
|---|---|---|
| `job_market_overview` | `total_job_postings`, `unique_companies`, `unique_countries`, `remote_jobs`, `overall_avg_salary_usd`, `remote_job_pct`, `unique_technical_skills`, `top_skill_mentions` | Whole Number / Decimal Number |
| `job_market_overview` | `top_demanded_skill` | Text |
| `salary_records` | `salary_annual_usd` | Decimal Number |
| `salary_records` | `job_work_from_home`, `job_no_degree_mention` | True/False |
| `job_title_distribution` | `job_count`, `avg_salary_usd` | Whole Number / Decimal Number |
| `skills_demand`, `cloud_tools_demand` | `mention_count`, `avg_salary_usd`, `pct_of_all_jobs` | Whole Number / Decimal Number |
| `monthly_job_trends` | `posted_month` | Text |
| `monthly_job_trends` | `job_count` | Whole Number |

If Power BI inferred a numeric column as Text (or vice versa), change it here, then **Home → Close & Apply**.

---

## Step 2 — Create the measures table and DAX measures

1. **Home → Enter Data**. Name the table `_Measures`, keep one column (`Column1`), leave one blank row → **Load**.
2. In the **Data** pane, right-click the `_Measures` table → **New measure**. Paste each definition below one at a time (use **Enter** to confirm; the measure appears under `_Measures`).

**8 KPI measures shown on this page:**

```dax
Total Job Postings (Overview) = MAX ( 'job_market_overview'[total_job_postings] )
```

```dax
Unique Companies = MAX ( 'job_market_overview'[unique_companies] )
```

```dax
Unique Countries = MAX ( 'job_market_overview'[unique_countries] )
```

```dax
Remote Job % (Overview) = MAX ( 'job_market_overview'[remote_job_pct] ) / 100
```

```dax
Overall Avg Salary = MAX ( 'job_market_overview'[overall_avg_salary_usd] )
```

```dax
Unique Skills = MAX ( 'job_market_overview'[unique_technical_skills] )
```

```dax
Top Skill = MAX ( 'job_market_overview'[top_demanded_skill] )
```

```dax
Top Skill Mentions = MAX ( 'job_market_overview'[top_skill_mentions] )
```

**Optional supporting measures** (used on later pages or tooltips):

```dax
Total Job Postings = SUM ( 'job_title_distribution'[job_count] )
```

```dax
Remote Jobs = MAX ( 'job_market_overview'[remote_jobs] )
```

```dax
Avg Annual Salary = AVERAGE ( 'salary_records'[salary_annual_usd] )
```

```dax
Salary Records = COUNTROWS ( 'salary_records' )
```

> Tip: select `Remote Job % (Overview)` → **Measure tools → Format: Percentage**, 2 decimals. Select `Overall Avg Salary` → Format: Currency, `$ English (United States)`, 0 decimals. Select `Total Job Postings (Overview)` and `Top Skill Mentions` → comma thousands separator.

After creating the measures, you can hide `_Measures[Column1]` (right-click the column → **Hide in report view**).

---

## Step 3 — Create Page 1 and set the theme

1. At the bottom, rename the existing page to **Executive Overview** (right-click the page tab → Rename).
2. **View → Themes → Browse for themes** → select `power_bi\theme\GroupH_Theme.json` → **Open**. This applies the Group H palette (navy `#12355B`, teal `#1B7F79`, orange `#E07A5F`, gold `#D4A017`, purple `#6A4C93`).
3. Confirm canvas size: **Format page → Canvas settings → 16:9** (1280 × 720). This is the default in current Power BI Desktop.
4. Page background: **Format page → Canvas background** → `#F4F6F9`, transparency 0%.

---

## Step 4 — Add the header strip

1. **Insert → Shapes → Rectangle** → drag across the top: X 0, Y 0, width 1280, height 64.
   - Format shape → Fill `#12355B`, Line off.
   - Optional second thin rectangle: X 0, Y 64, width 1280, height 4, fill `#D4A017`.
2. **Insert → Text box** over the bar: `Job Market & Tech Skills Demand — Executive Overview` — Segoe UI Semibold, 20 pt, white.
3. Add a smaller text box right-aligned: `Group H | 785,640 clean postings | 2023` — 11 pt, `#DCE6F0`.

---

## Step 5 — Add the 8 KPI cards (top row)

Use the classic **Card** visual (Visualizations pane → **Card**, the icon with a single number) eight times.

Suggested layout for 1280 px width: Y = 76, height = 88, width = 148, gap = 8, starting X = 12  
X positions: 12, 168, 324, 480, 636, 792, 948, 1104.

For each card: select the card → in **Fields**, drag the measure → in **Format visual** set:
- **Callout value** → font Segoe UI Semibold, 20–22 pt, colour `#12355B` (or the accent colour for that card).
- **Category label** → On, font 9 pt, colour `#55606D`.
- **Card → Background**: white `#FFFFFF`, transparency 0%, rounded corners 6 px.
- **Card → Border**: On, `#D0D7DE`, 1 px.
- Rename the visual (Selection pane) to the KPI name.

| # | Card measure | Expected value | Accent |
|---|---|---|---|
| 1 | `Total Job Postings (Overview)` | 785,640 | navy `#12355B` |
| 2 | `Unique Companies` | 139,984 | navy |
| 3 | `Unique Countries` | 161 | navy |
| 4 | `Remote Job % (Overview)` | 8.85% | teal `#1B7F79` |
| 5 | `Overall Avg Salary` | $114,879 | teal |
| 6 | `Unique Skills` | 252 | orange `#E07A5F` |
| 7 | `Top Skill` | SQL | orange |
| 8 | `Top Skill Mentions` | 384,822 | gold `#D4A017` |

> If the card's category label shows the measure name, type a friendly label in the card's **Fields → Category label** or rename the measure. (In the card's Format pane, **Category label** is under the card settings; in newer card visuals it may be a toggle.)

**Checkpoint:** all eight cards show the exact expected values above.

---

## Step 6 — Middle-left: Top 8 skills by mentions (bar chart)

1. Visualizations → **Clustered bar chart**.
2. Fields:
   - **Y-axis:** `skills_demand[skill]`
   - **X-axis:** `skills_demand[mention_count]` (aggregation: Sum)
3. With the visual selected, open **Filters** pane → drag `skills_demand[mention_count]` (or `skill`) into **Filters on this visual** → Filter type **Top N** → Show items **Top 8** → By value: `skills_demand[mention_count]` (Sum) → **Apply filter**.
4. Sort: click **… → Sort axis → mention_count → Descending**.
5. Format:
   - **Bars → Colors:** `#12355B`
   - **Data labels → On**, 9 pt, white or `#222830` (choose one that is readable on bars)
   - **Title:** `Top 8 Skills by Mentions` (14 pt bold, `#12355B`)
   - Background white, border `#D0D7DE`, rounded corners 6 px.
6. Position: X 12, Y 176, width 620, height 200.

Expected order: SQL, Python, AWS, Azure, R, Tableau, Excel, Spark (then Power BI, Java if you expand to Top 10).

---

## Step 7 — Middle-right: average salary by role (bar chart)

1. Visualizations → **Clustered bar chart**.
2. Fields:
   - **Y-axis:** `job_title_distribution[job_title_short]`
   - **X-axis:** `job_title_distribution[avg_salary_usd]` (aggregation: Average or Sum — one row per role, both give the same value)
3. Sort: **… → Sort axis → avg_salary_usd → Descending**.
4. Format:
   - **Bars → Colors:** `#1B7F79`
   - **Data labels → On**, display units None, Value decimals 0, include `$` via **Format → Data labels → Value → Format: Currency** if available (classic data labels show numbers only).
   - **Title:** `Average Annual Salary by Role (USD)`
   - White background, border, rounded corners.
5. Position: X 648, Y 176, width 620, height 200.

Expected top roles: Senior Data Scientist $147,117; Senior Data Engineer $142,630; ML Engineer $124,856; Data Engineer $126,377; Data Scientist $125,778; Data Analyst $87,416.

---

## Step 8 — Bottom-left: monthly posting trend (area or line chart)

1. Visualizations → **Area chart** (or Line chart).
2. Fields:
   - **X-axis:** `monthly_job_trends[posted_month]`
   - **Y-axis:** `monthly_job_trends[job_count]` (Sum)
3. Format:
   - **Line → Colors:** `#E07A5F`; **Area → Transparency:** 75% (soft fill)
   - **Markers → On** (optional)
   - **Title:** `Monthly Job Posting Volume (2023)`
   - White background, border, rounded corners.
4. Position: X 12, Y 388, width 620, height 200.

Expected: high in Jan 91,816, dip in May 52,101, second peak Aug 75,145.

> Note: `posted_month` sorts alphabetically (`Apr`, `Aug`, ...). To get calendar order, create a calculated column in `monthly_job_trends`: **Table tools → New column** → `Month No = MONTH ( DATEVALUE ( "1 " & 'monthly_job_trends'[posted_month] & " 2023" ) )` — then in the visual, **… → Sort axis → Month No**, then `posted_month`. Alternatively use `monthly_job_trends[posted_month]` as-is for a first pass.

---

## Step 9 — Bottom-right: Top 8 cloud / BI / DevOps tools (bar chart)

1. Visualizations → **Clustered bar chart**.
2. Fields:
   - **Y-axis:** `cloud_tools_demand[skill]`
   - **X-axis:** `cloud_tools_demand[mention_count]` (Sum)
3. Top N filter: `mention_count` → Top 8. Sort descending.
4. Format: bars `#6A4C93` (purple); data labels On; title `Top Cloud / BI / DevOps Tools`; white background, border, rounded corners.
5. Position: X 648, Y 388, width 620, height 200.

Expected leaders: AWS, Azure, Tableau, Excel, Power BI, Databricks, GCP, Git.

---

## Step 10 — Slicers (optional on Page 1) and footer note

**Footer note (recommended — add this):**
Insert → Text box at X 12, Y 600, width 560, height 30:  
`Salary figures are based on 32,660 postings (4.16%) with reliable annualised salary ($15,000–$600,000, USD).`

**Slicers:** The spec suggests slicers for `dim_job_title[job_title_short]`, `dim_country[job_country]`, and `salary_records[job_work_from_home]`. On Page 1 the aggregate charts (`skills_demand`, `job_title_distribution`, `monthly_job_trends`, `cloud_tools_demand`) are **disconnected** from those dimension tables, so slicers will only filter visuals built on `salary_records`. Two options:

- **Simplest for Page 1:** leave the slicer strip off the Executive Overview (it is a static one-screen summary) and add the slicers on **Page 2 — Job Market & Compensation**, where the main visuals use `salary_records` / related tables.
- **If you want slicers on Page 1:** place them at Y 636 (height 72), width ~300 each: **Slicer** visual → Field `dim_job_title[job_title_short]` (Dropdown or Between list), another for `dim_country[job_country]`, and another for `salary_records[job_work_from_home]` (Tile/Buttons). Expect them to filter only the salary-record-based visuals unless you add the relationships listed in Step 11.

---

## Step 11 — Model relationships (needed for Page 2+ and filters)

Open **Model view** (left rail) and create these links by dragging the fields (verify cardinality **Many to one (*:1)**, cross-filter **Single**):

| From (many) | To (one) |
|---|---|
| `salary_records[job_title_short]` | `dim_job_title[job_title_short]` |
| `salary_records[job_country]` | `dim_country[job_country]` |
| `monthly_job_trends[posted_month]` | `dim_date[posted_month]` |
| `skills_by_job_category[job_title_short]` | `dim_job_title[job_title_short]` |
| `skills_by_job_category[skill]` | `skills_demand[skill]` |
| `ml_future_recommendations[job_title_short]` | `dim_job_title[job_title_short]` |

Keep `job_market_overview`, `spark_ml_comparison`, GitHub tables, and the pre-aggregated tables (`job_title_distribution`, `location_analysis`, `experience_analysis`) unrelated.

---

## Step 12 — Save and verify

1. **File → Save as** → `C:\BigDataProject\power_bi\GroupH_Job_Market_Dashboard.pbix`.
2. Compare your page with `power_bi\dashboards\charts\14_executive_dashboard_overview.png`.
3. Acceptance checklist for this page:
   - [ ] 8 KPI cards show 785,640 / 139,984 / 161 / 8.85% / $114,879 / 252 / SQL / 384,822.
   - [ ] Top skills bar shows SQL first with 384,822, Python second with 380,883.
   - [ ] Role salary bar shows Senior Data Scientist highest ($147,117) and Data Analyst visible lower ($87,416).
   - [ ] Monthly trend shows the Jan peak (91,816) and May low (52,101).
   - [ ] Cloud tool bar shows AWS first (145,377).
4. Next pages: repeat the same pattern using Section 3 of `PowerBI_Dashboard_Specification.md` (Pages 2–6) and the remaining measures in `Star_Schema_and_DAX_Measures.md`.
5. Sharing: send the saved `.pbix`, or **Home → Publish** to Power BI Service (requires sign-in) and share the report link.

---

## Troubleshooting

| Symptom | Fix |
|---|---|
| CSV loads with all data in one column | In the preview dialog set Delimiter = Comma and File Origin = 65001: Unicode (UTF-8), then Load. |
| `posted_month` sorts alphabetically | Create the `Month No` column (Step 8), then use **Sort axis → Month No**. |
| A KPI card shows `(Blank)` | Check the table/column name in the measure, and that `job_market_overview` has one row. |
| Bar chart shows 252 skills | Add the **Top N = 8** filter (Step 6.3). |
| Salary values appear as text | Set `salary_annual_usd`, `avg_salary_usd` to Decimal Number in Power Query. |
| Theme colours not applied | **View → Themes → Browse for themes** and select `GroupH_Theme.json`; new visuals pick up the theme, existing visuals may keep manual overrides. |
