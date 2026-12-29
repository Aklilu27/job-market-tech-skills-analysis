# How to View the Dashboard, Share Notebooks, and Import into Zeppelin / Power BI

Quick-start guide for Group H — Section A (December 2026).

---

## 1. View the Dashboard Right Now (no installation)

Two ready-made ways to see the dashboard visuals immediately:

| Option | File | What you see |
|---|---|---|
| **Interactive HTML preview (recommended)** | `power_bi/dashboard_preview.html` | KPIs, top-skills table, ML comparison, role uplift, and all 14 charts in one scrollable page (opens in Chrome/Edge). |
| **Reference PDF** | `presentation/GroupH_Final_Presentation.pdf` and `reports/Final_Project_Report.pdf` | Charts embedded in slides/report pages. |

Open the HTML preview by double-clicking it, or run:

```powershell
start "" "C:\BigDataProject\power_bi\dashboard_preview.html"
```

> The HTML page is a **static reference preview** (offline, no server needed). The fully interactive dashboard is built in Power BI Desktop from the validated datasets — see Section 4.

---

## 2. Share the Notebooks with Group Members

Ready-to-send ZIP files are in `C:\BigDataProject\share\`:

| File | Size | Contents | Send when... |
|---|---|---|---|
| `GroupH_Zeppelin_Notebooks.zip` | ~15 KB | The 4 executed `.zpln` notebooks only | A member just needs the notebooks |
| `GroupH_PowerBI_Package.zip` | ~1.8 MB | 20 datasets + 14 charts + dashboard docs + HTML preview | A member builds/views the Power BI side |
| `GroupH_Project_Handoff.zip` | ~10.6 MB | Everything: notebooks, reports, presentation, docs, Power BI package, scripts, config, `PROJECT_STATUS.md` | Full project handoff to a member or instructor |

**Steps:** attach the ZIP to WhatsApp / Telegram / email / Google Drive and share the link. The recipient unzips it; no paths or accounts are required.

> What NOT to send: `dataset/raw/data_jobs.csv` is ~220 MB and `dataset/processed/` holds large Parquet files. They are not in the handoff ZIP; the analytics outputs and exports already contain everything needed to review and rebuild.

---

## 3. Import the Notebooks into Apache Zeppelin

### 3.1 Start the environment (Docker Desktop must be running)

1. Open **Docker Desktop** from the Start menu and wait until it says *Engine running*.
2. In PowerShell:

```powershell
cd C:\BigDataProject
docker compose up -d
docker compose ps
```

3. Wait 30–60 seconds, then open **http://localhost:8080** (Zeppelin UI).

The 4 notebooks are already in `C:\BigDataProject\notebooks\`, which is mounted into the container at `/notebook`, so they normally appear automatically under **Notebook → Browse** after startup:

- `01_Week2_Data_Ingestion_and_Validation_2NA1GG72X`
- `02_Week3_Cleaning_Transformation_and_EDA_2NCNPTSPQ`
- `03_Week4_NLP_Skills_and_BI_Export_2NCTCD2JV`
- `04_Week5_Machine_Learning_and_Recommendations_2NA7V318V`

Each paragraph already shows its saved output (tables, counts, printed results) and status `FINISHED` — you do **not** need to re-run them to view the results.

### 3.2 Import a `.zpln` file manually (e.g., after receiving the ZIP)

1. Unzip `GroupH_Zeppelin_Notebooks.zip` to get the 4 `.zpln` files.
2. In Zeppelin at http://localhost:8080, click **Notebook** (left menu) → **Import Note** (top of the notebook list).
3. Choose **Select JSON file** → pick one `.zpln` file (or a `.json` file) → **Import**.
4. Repeat for each of the 4 files. Imported copies appear in the Notebook list.
5. To run a paragraph again, click the play button on that paragraph (requires the container and `/data/raw` mount to be available).

**Alternative (copy method):** copy the `.zpln` files directly into `C:\BigDataProject\notebooks\` and restart Zeppelin (`docker compose restart grouph-zeppelin`). They appear in the Notebook list automatically.

### 3.3 Troubleshooting

- **http://localhost:8080 does not open** → Docker Desktop is not running. Start it, then run `docker compose up -d` again.
- **Notebook list is empty** → check that the `.zpln` files are inside `C:\BigDataProject\notebooks\` (not a sub-folder) and refresh the browser.
- **Port 8080 already in use** → close the other service or change the host port mapping in `docker-compose.yml`.
- **Container exits / PySpark dies** → ensure Docker Desktop has at least 6–8 GB memory available; the Zeppelin container is limited to 4096 MB by design.

---

## 4. Import the Data into Power BI Desktop

Power BI Desktop is **not currently installed** on this PC. Install it first (free):

- Microsoft Store → search **Power BI Desktop** → Install, **or**
- https://www.microsoft.com/en-us/download/details.aspx?id=58494

### 4.1 Load all 26 validated CSV tables

1. Open **Power BI Desktop** → **Get data** → **Text/CSV**.
2. Navigate to `C:\BigDataProject\power_bi\datasets\` (or the `datasets` folder from `GroupH_PowerBI_Package.zip`).
3. Select all 26 CSVs (`Ctrl+A`) → **Open** → **Load** (or **Transform Data** to review column types first). This includes the 3 skill-demand forecast tables (`ml_future_demand_skills`, `ml_skill_demand_forecast`, `ml_skill_forecast_metrics`) used on Page 5.
   - Faster alternative: **Get data → Folder** → connect to `power_bi\datasets\` → **Transform Data** → expand `Content` → **Close & Apply**.
4. Save the file as `power_bi\GroupH_Job_Market_Dashboard.pbix`.

### 4.2 Create the star-schema relationships (Model view)

In **Model view**, drag the key fields to create these links (all single-direction, many-to-one):

| From (many) | To (one) |
|---|---|
| `salary_records[job_title_short]` | `dim_job_title[job_title_short]` |
| `salary_records[job_country]` | `dim_country[job_country]` |
| `monthly_job_trends[posted_month]` | `dim_date[posted_month]` |
| `skills_by_job_category[job_title_short]` | `dim_job_title[job_title_short]` |
| `skills_by_job_category[skill]` | `skills_demand[skill]` |
| `ml_future_recommendations[job_title_short]` | `dim_job_title[job_title_short]` |

Keep the pre-aggregated tables (`job_title_distribution`, `location_analysis`, `experience_analysis`) and the GitHub tables **unrelated** to avoid ambiguous filter paths.

### 4.3 Add the DAX measures

1. **Home → New Measure** for the KPI cards and calculations.
2. Copy measure definitions from `power_bi/documentation/Star_Schema_and_DAX_Measures.md` (executive KPIs, salary statistics, skill measures, market measures, ML measures, GitHub measures).
3. Add your own simple measures if needed, e.g.:

```dax
Total Job Postings = SUM ( job_market_overview[total_job_postings] )
Average Salary = AVERAGE ( salary_records[salary_annual_usd] )
```

### 4.4 Build the six report pages

Follow `power_bi/documentation/PowerBI_Dashboard_Specification.md` for layout, chart types and colour palette (navy `#12355B`, teal `#1B7F79`, orange `#E07A5F`, gold `#D4A017`):

1. Executive Overview
2. Job Market & Compensation
3. Skill Demand Analysis
4. NLP Skill Taxonomy Explorer
5. Machine Learning & Predictions (model comparison, salary uplift, future skill-demand forecast)
6. GitHub Technology Trends

For a click-by-click walkthrough of the first page (KPI cards, bar charts, trend, slicers, validation values), use **`power_bi/documentation/Executive_Overview_Build_Guide.md`**. Apply the ready-made theme with **View → Themes → Browse for themes** → `power_bi/theme/GroupH_Theme.json`.

The 14 PNGs in `power_bi/dashboards/charts/` can be used as visual references while building.

### 4.5 Share the finished Power BI report

- Send the saved `.pbix` file, **or**
- **File → Publish** to Power BI Service (needs a free/ organisational Power BI account) and share the dashboard link with the group/instructor.

---

## 5. File Locations at a Glance

| What | Where |
|---|---|
| Instant dashboard preview | `power_bi\dashboard_preview.html` |
| Power BI datasets (26 CSV) | `power_bi\datasets\` |
| Power BI charts (14 PNG) | `power_bi\dashboards\charts\` |
| Dashboard spec + DAX + schema | `power_bi\documentation\` |
| Zeppelin notebooks (4 `.zpln`) | `notebooks\` |
| Share ZIPs | `share\` |
| Reports (DOCX/PDF) | `reports\` |
| Final presentation (PPTX/PDF) | `presentation\` |
| Project status | `PROJECT_STATUS.md` |
