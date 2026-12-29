# Data Dictionary — Group H Big Data & BI Project

## 1. Processed Job Postings (`dataset/processed/jobs_clean` — Snappy Parquet, 785,640 rows)

| Column Name | Data Type | Description |
|---|---|---|
| `job_title_short` | string | Standardized short job category (e.g., Data Analyst, Data Engineer, Data Scientist). |
| `job_title` | string | Full original job posting title. |
| `job_location` | string | City/state/region of the job posting (`Unknown` if missing). |
| `job_via` | string | Recruitment platform or aggregator source. |
| `job_schedule_type` | string | Employment schedule (Full-time, Part-time, Contractor, Internship, Not Specified). |
| `job_work_from_home` | boolean | `true` if remote work is offered (8.85% of postings), `false` otherwise. |
| `search_location` | string | Search query country/region. |
| `job_posted_date` | timestamp | Original posting timestamp. |
| `posted_year` | integer | Extracted posting year. |
| `posted_month` | string | Extracted `yyyy-MM` posting month. |
| `job_no_degree_mention` | boolean | `true` if no university degree is explicitly mentioned. |
| `job_health_insurance` | boolean | `true` if health insurance is mentioned. |
| `job_country` | string | Standardized country name (161 unique countries). |
| `salary_rate` | string | Original salary period (`year`, `hour`, etc.). |
| `salary_year_avg` | double | Original annual salary average (if provided). |
| `salary_hour_avg` | double | Original hourly wage average (if provided). |
| `salary_annual_usd` | double | Unified annualized USD salary (`salary_year_avg` or `salary_hour_avg * 2080`), bounded to `$15,000–$600,000` (32,660 valid records). |
| `company_name` | string | Hiring organization name (139,984 unique companies). |
| `job_skills` | string | Semi-structured list of required technical skills. |
| `job_type_skills` | string | Semi-structured dictionary mapping skill categories to skill lists. |

## 2. Reference Parquet Tables
- `dataset/processed/companies_ref` (1,000 rows): `Ranking`, `Company`, `Market Cap`, `Stock`, `Country`, `Sector`, `Industry`.
- `dataset/processed/wellfound_ref` (11,420 rows): `company_name`, `domain`, `website_url`, `location`, `founder_or_ceo`, `linkedin_url`, `twitter_url`, `wellfound_url`.
