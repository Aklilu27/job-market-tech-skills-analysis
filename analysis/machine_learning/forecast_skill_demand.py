"""Project 2027 skill demand from 2023 postings and recommend skills.

Builds monthly skill-mention shares from the 785,640 cleaned 2023 job postings
(dataset/processed/jobs_clean), backtests five forecasting approaches on a
3-month holdout (Oct-Dec 2023), refits the selected ML model (pooled Ridge
autoregression) on all 12 months and recursively projects Jan 2024-Dec 2027.
The 2027 results are exploratory long-range projections based on 2023 data.

Outputs written to power_bi/datasets/:
  ml_future_demand_skills.csv     ranked exploratory 2027 skill projections
  ml_skill_demand_forecast.csv    monthly actual + projected share for eligible skills
  ml_skill_forecast_metrics.csv   holdout backtest comparison (Oct-Dec 2023)

Also writes the chart:
  power_bi/dashboards/charts/07_ml_2027_skill_demand_projection.png
"""

from __future__ import annotations

import ast
from collections import Counter
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from scipy.stats import spearmanr
from sklearn.ensemble import RandomForestRegressor
from sklearn.linear_model import Ridge
from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler

ROOT = Path(__file__).resolve().parents[2]
PQ_PATH = ROOT / "dataset" / "processed" / "jobs_clean"
DS_DIR = ROOT / "power_bi" / "datasets"
CHART_DIR = ROOT / "power_bi" / "dashboards" / "charts"

MIN_MEAN_SHARE_PCT = 0.10  # eligible skills: mean monthly share of postings >= 0.10%
TOP_N = 10  # skills recommended as top future demand
GROWTH_MIN_FORECAST_SHARE_PCT = 0.50  # min forecast share to be ranked as "fastest rising"
FORECAST_YEAR = 2027
HORIZON = 48  # recursive projection months Jan 2024-Dec 2027
RIDGE_ALPHA = 3.0  # selected on training months only (rolling-origin check)
TRAIN_ORIGINS = list(range(2, 8))  # Mar..Aug origins -> targets Apr..Sep 2023
TEST_ORIGINS = [8, 9, 10]  # Sep/Oct/Nov origins -> targets Oct/Nov/Dec 2023


# ----------------------------------------------------------------------------
# 1. Data: monthly skill-mention share matrix (skills x months)
# ----------------------------------------------------------------------------
def build_skill_share_matrix(pq_path: Path) -> tuple[pd.DataFrame, pd.Series, list[str]]:
    df = pd.read_parquet(pq_path, columns=["posted_month", "job_skills"])
    months = sorted(df["posted_month"].unique())
    jobs = df.groupby("posted_month").size().reindex(months)

    mentions: dict[str, Counter] = {}
    for month, grp in df.groupby("posted_month"):
        counter: Counter = Counter()
        for skills in grp["job_skills"].dropna():
            counter.update(set(ast.literal_eval(skills)))
        mentions[month] = counter

    all_skills = sorted(set().union(*[set(c) for c in mentions.values()]))
    counts = pd.DataFrame(
        {month: [mentions[month].get(skill, 0) for skill in all_skills] for month in months},
        index=all_skills,
    )
    share_pct = counts.div(jobs, axis=1) * 100.0
    overall_share_pct = counts.sum(axis=1) / jobs.sum() * 100.0
    return share_pct, overall_share_pct.loc[all_skills], months


# ----------------------------------------------------------------------------
# 2. Features and forecasting models (pooled across skills)
# ----------------------------------------------------------------------------
def make_features(series: np.ndarray, t: int) -> np.ndarray:
    """Features for predicting month t+1 from data available up to month t."""
    lag1, lag2, lag3 = series[:, t], series[:, t - 1], series[:, t - 2]
    roll3 = (lag1 + lag2 + lag3) / 3.0
    diff1, diff2 = lag1 - lag2, lag2 - lag3
    momentum3 = lag1 - lag3
    level = series[:, : t + 1].mean(axis=1)
    rel_level = lag1 / (level + 1e-6)
    return np.column_stack([lag1, lag2, lag3, roll3, diff1, diff2, momentum3, level, rel_level])


def build_training_set(series: np.ndarray, origins: list[int]) -> tuple[np.ndarray, np.ndarray]:
    xs, ys = [], []
    for t in origins:
        xs.append(make_features(series, t))
        ys.append(series[:, t + 1])
    return np.vstack(xs), np.concatenate(ys)


def recursive_forecast(model, series: np.ndarray, horizon: int) -> np.ndarray:
    """Roll the model forward `horizon` months; returns (horizon, n_skills)."""
    history = series.copy()
    preds = []
    for _ in range(horizon):
        x = make_features(history, history.shape[1] - 1)
        p = np.clip(model.predict(x), 0.0, None)
        history = np.column_stack([history, p])
        preds.append(p)
    return np.vstack(preds)


def per_skill_linear_trend(series: np.ndarray, origins: list[int]) -> np.ndarray:
    """Baseline: OLS linear trend fitted per skill on months 0..t."""
    preds = []
    for t in origins:
        xs = np.arange(t + 1, dtype=float)
        y = series[:, : t + 1]
        x_mean = xs.mean()
        slope = ((y - y.mean(axis=1, keepdims=True)) * (xs - x_mean)).sum(axis=1) / ((xs - x_mean) ** 2).sum()
        preds.append(np.clip(y.mean(axis=1) + slope * ((t + 1) - x_mean), 0.0, None))
    return np.concatenate(preds)


def evaluate(y_true: np.ndarray, y_pred: np.ndarray, n_skills: int, origins: list[int]) -> dict[str, float]:
    """Holdout metrics. Rank metrics are averaged over the test origins."""
    mae = mean_absolute_error(y_true, y_pred)
    rmse = float(np.sqrt(mean_squared_error(y_true, y_pred)))
    r2 = r2_score(y_true, y_pred)

    rank_corrs, top10_overlaps = [], []
    for i in range(len(origins)):
        a = y_true[i * n_skills : (i + 1) * n_skills]
        p = y_pred[i * n_skills : (i + 1) * n_skills]
        rank_corrs.append(spearmanr(a, p).statistic)
        top10_overlaps.append(len(set(np.argsort(-a)[:TOP_N]) & set(np.argsort(-p)[:TOP_N])))
    return {
        "MAE": round(float(mae), 4),
        "RMSE": round(rmse, 4),
        "R2": round(float(r2), 4),
        "Spearman": round(float(np.mean(rank_corrs)), 4),
        "Top10_Overlap": round(float(np.mean(top10_overlaps)), 2),
    }


def main() -> None:
    DS_DIR.mkdir(parents=True, exist_ok=True)
    CHART_DIR.mkdir(parents=True, exist_ok=True)

    share_pct, overall_share_pct, months = build_skill_share_matrix(PQ_PATH)
    mean_share = share_pct.mean(axis=1)
    eligible = mean_share[mean_share >= MIN_MEAN_SHARE_PCT].index.tolist()
    X = share_pct.loc[eligible].to_numpy()
    n_skills = len(eligible)
    print(f"Months: {months[0]}..{months[-1]} | eligible skills: {n_skills}/{share_pct.shape[0]}")

    # ------------------------------------------------------------------
    # 3. Holdout backtest: train on Mar-Aug origins, test on Oct-Dec targets
    # ------------------------------------------------------------------
    X_train, y_train = build_training_set(X, TRAIN_ORIGINS)
    X_test, y_test = build_training_set(X, TEST_ORIGINS)
    naive_test = np.concatenate([X[:, t] for t in TEST_ORIGINS])
    ma3_test = np.concatenate([X[:, t - 2 : t + 1].mean(axis=1) for t in TEST_ORIGINS])

    ridge = make_pipeline(StandardScaler(), Ridge(alpha=RIDGE_ALPHA))
    ridge.fit(X_train, y_train)
    ridge_test = np.clip(ridge.predict(X_test), 0.0, None)

    forest = RandomForestRegressor(n_estimators=300, max_depth=4, min_samples_leaf=10, random_state=42, n_jobs=-1)
    forest.fit(X_train, y_train)
    forest_test = np.clip(forest.predict(X_test), 0.0, None)

    trend_test = per_skill_linear_trend(X, TEST_ORIGINS)

    backtest_rows = []
    candidates = [
        ("Naive Persistence", "Baseline", naive_test),
        ("3-Month Moving Average", "Baseline", ma3_test),
        ("Per-Skill Linear Trend", "Baseline", trend_test),
        ("Ridge Autoregression", "Scikit-learn", ridge_test),
        ("Random Forest Regressor", "Scikit-learn", forest_test),
    ]
    for name, engine, pred in candidates:
        metrics = evaluate(y_test, pred, n_skills, TEST_ORIGINS)
        backtest_rows.append({"Model": name, "Engine": engine, **metrics})
        print(
            f"[{engine:12s}] {name:24s} MAE={metrics['MAE']:.4f} pp | RMSE={metrics['RMSE']:.4f} pp "
            f"| R2={metrics['R2']:.4f} | Spearman={metrics['Spearman']:.4f} | Top10={metrics['Top10_Overlap']}/10"
        )
    metrics_df = pd.DataFrame(backtest_rows)
    metrics_df.to_csv(DS_DIR / "ml_skill_forecast_metrics.csv", index=False)

    # ------------------------------------------------------------------
    # 4. Refit Ridge on all 12 months and recursively project through 2027
    # ------------------------------------------------------------------
    all_origins = list(range(2, len(months) - 1))  # Mar..Nov origins -> targets Apr..Dec
    X_all, y_all = build_training_set(X, all_origins)
    final_model = make_pipeline(StandardScaler(), Ridge(alpha=RIDGE_ALPHA))
    final_model.fit(X_all, y_all)
    forecast = recursive_forecast(final_model, X, HORIZON)  # (48, n_skills)
    forecast_months = (
        pd.period_range(start=months[-1], periods=HORIZON + 1, freq="M")[1:]
        .astype(str)
        .tolist()
    )
    forecast_year_indices = [
        i for i, month in enumerate(forecast_months) if month.startswith(f"{FORECAST_YEAR}-")
    ]
    if len(forecast_year_indices) != 12:
        raise ValueError(
            f"The {HORIZON}-month projection from {months[-1]} does not cover all of {FORECAST_YEAR}."
        )
    forecast_year = forecast[forecast_year_indices]

    q4_share = X[:, -3:].mean(axis=1)  # Oct-Dec 2023 average share
    forecast_year_share = forecast_year.mean(axis=0)
    forecast_year_end_share = forecast[forecast_year_indices[-1]]
    growth_pct = (forecast_year_share / np.maximum(q4_share, 1e-9) - 1.0) * 100.0
    growth_pp = forecast_year_share - q4_share

    skills_df = pd.read_csv(DS_DIR / "skills_demand.csv")
    category_map = skills_df.set_index("skill")["skill_category"].to_dict()

    out = pd.DataFrame(
        {
            "skill": eligible,
            "skill_category": [category_map.get(s, "Other Technical Skill") for s in eligible],
            "share_2023_pct": overall_share_pct[eligible].to_numpy(),
            "share_q4_2023_pct": q4_share,
            "data_cutoff_month": months[-1],
            "forecast_year": FORECAST_YEAR,
            "forecast_share_2027_pct": forecast_year_share,
            "forecast_dec_2027_pct": forecast_year_end_share,
            "projection_note": "Exploratory long-range projection from 2023 data only",
            "forecast_growth_pct": growth_pct,
            "forecast_growth_pp": growth_pp,
        }
    )
    out["forecast_rank"] = out["forecast_share_2027_pct"].rank(ascending=False, method="min").astype(int)
    out = out.sort_values("forecast_rank").reset_index(drop=True)

    # Growth rank among established skills (forecast share >= 0.5%) to avoid tiny-skill noise
    established = out["forecast_share_2027_pct"] >= GROWTH_MIN_FORECAST_SHARE_PCT
    out["growth_rank"] = pd.Series(pd.NA, index=out.index, dtype="Int64")
    out.loc[established, "growth_rank"] = (
        out.loc[established, "forecast_growth_pct"].rank(ascending=False, method="min").astype("Int64")
    )

    out["trend_label"] = np.select(
        [out["forecast_growth_pct"] >= 2.0, out["forecast_growth_pct"] <= -2.0],
        ["Rising", "Declining"],
        default="Stable",
    )
    out["recommended_top10"] = np.where(out["forecast_rank"] <= TOP_N, "Yes", "No")

    out = out[
        [
            "forecast_rank",
            "skill",
            "skill_category",
            "share_2023_pct",
            "share_q4_2023_pct",
            "data_cutoff_month",
            "forecast_year",
            "forecast_share_2027_pct",
            "forecast_dec_2027_pct",
            "projection_note",
            "forecast_growth_pct",
            "forecast_growth_pp",
            "growth_rank",
            "trend_label",
            "recommended_top10",
        ]
    ].round(3)
    out.to_csv(DS_DIR / "ml_future_demand_skills.csv", index=False)

    # ------------------------------------------------------------------
    # 5. Monthly actual + projection series for all eligible skills
    # ------------------------------------------------------------------
    projection_skills = out["skill"].tolist()
    projection_indices = [eligible.index(skill) for skill in projection_skills]
    long_rows = []
    for idx, skill in zip(projection_indices, projection_skills):
        for m, value in zip(months, X[idx]):
            long_rows.append((skill, category_map.get(skill, "Other Technical Skill"), m, "Actual", round(float(value), 3)))
        for m, value in zip(forecast_months, forecast[:, idx]):
            long_rows.append((skill, category_map.get(skill, "Other Technical Skill"), m, "Forecast", round(float(value), 3)))
    long_df = pd.DataFrame(long_rows, columns=["skill", "skill_category", "month", "series_type", "demand_share_pct"])
    long_df["month_index"] = long_df["month"].map({m: i + 1 for i, m in enumerate(months + forecast_months)})
    long_df["data_cutoff_month"] = months[-1]
    long_df["projection_note"] = "Exploratory long-range projection from 2023 data only"
    long_df.to_csv(DS_DIR / "ml_skill_demand_forecast.csv", index=False)

    # ------------------------------------------------------------------
    # 6. Console summary + chart
    # ------------------------------------------------------------------
    print(
        f"\nTop 10 exploratory skill projections for {FORECAST_YEAR} "
        f"(trained on 2023 postings; not a current-demand estimate):"
    )
    print(
        out.loc[out["recommended_top10"] == "Yes", ["forecast_rank", "skill", "forecast_share_2027_pct", "forecast_growth_pct", "trend_label"]]
        .round(2)
        .to_string(index=False)
    )
    established_changes = out[established].sort_values("growth_rank").head(8)
    print("\nLargest projected changes among established skills (2027 share >= 0.5%):")
    print(established_changes[["skill", "forecast_share_2027_pct", "forecast_growth_pct", "growth_rank"]].round(2).to_string(index=False))

    make_chart(out, long_df, benchmark_rmse=metrics_df.set_index("Model").loc["Ridge Autoregression", "RMSE"])

    print(
        "\nSaved ml_future_demand_skills.csv, ml_skill_demand_forecast.csv, "
        "ml_skill_forecast_metrics.csv and 07_ml_2027_skill_demand_projection.png"
    )


def make_chart(skills: pd.DataFrame, long_df: pd.DataFrame, benchmark_rmse: float) -> None:
    plt.rcParams["font.sans-serif"] = ["Segoe UI", "DejaVu Sans", "Arial"]
    NAVY, BLUE, TEAL, AMBER, SLATE, LIGHT_BG = "#12355B", "#1B7F79", "#2E86AB", "#E07A5F", "#55606D", "#F4F6F9"

    fig = plt.figure(figsize=(16.5, 6.2), facecolor="white")
    gs = fig.add_gridspec(1, 3, width_ratios=[1.05, 1.05, 1.25], wspace=0.42, left=0.05, right=0.985, top=0.82, bottom=0.15)
    fig.suptitle(
        "Exploratory 2027 Skill Demand Projection from 2023 Data "
        "(Ridge autoregression; 3-month holdout RMSE %.3f pp)" % benchmark_rmse,
        fontsize=15,
        fontweight="bold",
        color=NAVY,
        y=0.96,
    )

    # Panel A: Top 10 recommended future-demand skills
    ax = fig.add_subplot(gs[0, 0])
    top10 = skills.loc[skills["recommended_top10"] == "Yes"].sort_values("forecast_share_2027_pct")
    bars = ax.barh(top10["skill"], top10["forecast_share_2027_pct"], color=TEAL)
    ax.set_facecolor(LIGHT_BG)
    ax.set_title("Top 10 Skills (Projected 2027 Average Share %)", fontsize=11, fontweight="bold", color=NAVY, loc="left")
    ax.set_xlabel("% of job postings mentioning skill", fontsize=9, color=SLATE)
    ax.grid(axis="x", linestyle="--", alpha=0.45)
    ax.tick_params(axis="y", labelsize=9)
    for b in bars:
        ax.text(b.get_width() + 0.8, b.get_y() + b.get_height() / 2, f"{b.get_width():.1f}%", va="center", fontsize=8.5, color=SLATE)
    ax.set_xlim(0, top10["forecast_share_2027_pct"].max() * 1.18)

    # Panel B: Fastest-rising established skills
    ax = fig.add_subplot(gs[0, 1])
    established_changes = skills.dropna(subset=["growth_rank"]).sort_values("growth_rank").head(8).iloc[::-1]
    colors = [AMBER if g >= 0 else "#BC4B51" for g in established_changes["forecast_growth_pct"]]
    bars = ax.barh(established_changes["skill"], established_changes["forecast_growth_pct"], color=colors)
    ax.set_facecolor(LIGHT_BG)
    ax.set_title("Largest Projected Changes vs Q4 2023", fontsize=11, fontweight="bold", color=NAVY, loc="left")
    ax.set_xlabel("% change in share (2027 avg vs Q4 2023)", fontsize=9, color=SLATE)
    ax.grid(axis="x", linestyle="--", alpha=0.45)
    ax.tick_params(axis="y", labelsize=9)
    for b in bars:
        w = b.get_width()
        ax.text(w + 0.15, b.get_y() + b.get_height() / 2, f"{w:+.1f}%", va="center", fontsize=8.5, color=SLATE)
    ax.set_xlim(
        min(0, established_changes["forecast_growth_pct"].min() * 1.25),
        established_changes["forecast_growth_pct"].max() * 1.3,
    )

    # Panel C: Actual 2023 + recursive projection through 2027
    ax = fig.add_subplot(gs[0, 2])
    palette = [NAVY, TEAL, AMBER, "#6A4C93", BLUE, "#8CB369"]
    focus = [s for s in ["python", "sql", "aws", "spark", "power bi"] if s in long_df["skill"].unique()]
    for color, skill in zip(palette, focus):
        sub = long_df[long_df["skill"] == skill].sort_values("month_index")
        actual = sub[sub["series_type"] == "Actual"]
        fcst = sub[sub["series_type"] == "Forecast"]
        ax.plot(actual["month_index"], actual["demand_share_pct"], color=color, linewidth=2.0, label=skill)
        ax.plot(
            [actual["month_index"].iloc[-1], *fcst["month_index"]],
            [actual["demand_share_pct"].iloc[-1], *fcst["demand_share_pct"]],
            color=color,
            linewidth=2.0,
            linestyle="--",
        )
    ax.axvline(12.5, color=SLATE, linestyle=":", linewidth=1.2)
    ax.text(12.7, ax.get_ylim()[1] * 0.97, "Projection →", fontsize=8.5, color=SLATE, va="top")
    ax.set_facecolor(LIGHT_BG)
    ax.set_title("Actual 2023 → Recursive Projection Through 2027", fontsize=11, fontweight="bold", color=NAVY, loc="left")
    ax.set_xticks([1, 13, 25, 37, 49, 60])
    ax.set_xticklabels(["Jan'23", "Jan'24", "Jan'25", "Jan'26", "Jan'27", "Dec'27"], fontsize=8.5)
    ax.set_ylabel("% of postings mentioning skill", fontsize=9, color=SLATE)
    ax.grid(axis="y", linestyle="--", alpha=0.45)
    ax.legend(fontsize=8, loc="center left", frameon=False, ncol=2)

    fig.savefig(CHART_DIR / "07_ml_2027_skill_demand_projection.png", dpi=200)
    plt.close(fig)


if __name__ == "__main__":
    main()
