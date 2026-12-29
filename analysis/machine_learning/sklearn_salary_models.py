"""Scikit-learn Salary Prediction & Future Skill Recommendation (Week 5)."""

import json
from pathlib import Path
import numpy as np
import pandas as pd
from sklearn.compose import ColumnTransformer
from sklearn.ensemble import RandomForestRegressor
from sklearn.linear_model import LinearRegression
from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score
from sklearn.model_selection import train_test_split
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder
from sklearn.tree import DecisionTreeRegressor


def main() -> None:
    pq_path = Path("c:/BigDataProject/dataset/processed/jobs_clean")
    out_dir = Path("c:/BigDataProject/power_bi/datasets")
    out_dir.mkdir(parents=True, exist_ok=True)

    df = pd.read_parquet(pq_path)
    df = df[df["salary_annual_usd"].notna()].copy()

    # Keep top 15 countries + Other
    top_countries = df["job_country"].value_counts().head(15).index.tolist()
    top_schedules = ["Full-time", "Part-time", "Contractor", "Internship"]

    df["country_grp"] = np.where(df["job_country"].isin(top_countries), df["job_country"], "Other")
    df["schedule_grp"] = np.where(df["job_schedule_type"].isin(top_schedules), df["job_schedule_type"], "Other")
    df["is_remote"] = df["job_work_from_home"].astype(int)
    df["no_degree"] = df["job_no_degree_mention"].astype(int)

    skills_lower = df["job_skills"].fillna("").str.lower()
    df["skill_count"] = np.where(df["job_skills"].isna(), 0, df["job_skills"].str.count(",") + 1)

    top_skills = ["python", "sql", "spark", "aws", "azure", "gcp", "tableau", "power bi", "r", "kafka"]
    skill_cols = []
    for sk in top_skills:
        cname = f"has_{sk.replace(' ', '_')}"
        df[cname] = skills_lower.str.contains(sk, regex=False).astype(int)
        skill_cols.append(cname)

    cat_cols = ["job_title_short", "country_grp", "schedule_grp"]
    num_cols = ["is_remote", "no_degree", "skill_count"] + skill_cols

    X = df[cat_cols + num_cols]
    y = df["salary_annual_usd"].astype(float)

    X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)

    pre = ColumnTransformer(
        transformers=[
            ("cat", OneHotEncoder(handle_unknown="ignore"), cat_cols),
            ("num", "passthrough", num_cols),
        ]
    )

    models = {
        "Linear Regression": LinearRegression(),
        "Decision Tree Regressor": DecisionTreeRegressor(max_depth=10, min_samples_leaf=10, random_state=42),
        "Random Forest Regressor": RandomForestRegressor(n_estimators=80, max_depth=12, min_samples_leaf=5, random_state=42, n_jobs=-1),
    }

    rows = []
    fitted = {}
    for name, est in models.items():
        pipe = Pipeline([("pre", pre), ("model", est)])
        pipe.fit(X_train, y_train)
        preds = pipe.predict(X_test)
        mae = mean_absolute_error(y_test, preds)
        mse = mean_squared_error(y_test, preds)
        rmse = float(np.sqrt(mse))
        r2 = r2_score(y_test, preds)
        rows.append(
            {
                "Model": name,
                "Engine": "Scikit-learn",
                "Train_Rows": len(X_train),
                "Test_Rows": len(X_test),
                "MAE": round(mae, 2),
                "MSE": round(mse, 2),
                "RMSE": round(rmse, 2),
                "R2": round(r2, 4),
            }
        )
        fitted[name] = pipe
        print(f"[Scikit-learn] {name:25s} -> MAE=${mae:,.2f} | RMSE=${rmse:,.2f} | R2={r2:.4f}")

    pd.DataFrame(rows).to_csv(out_dir / "sklearn_ml_comparison.csv", index=False)

    # Feature importances from Random Forest
    rf_pipe = fitted["Random Forest Regressor"]
    ohe_names = rf_pipe.named_steps["pre"].named_transformers_["cat"].get_feature_names_out(cat_cols).tolist()
    feat_names = ohe_names + num_cols
    importances = rf_pipe.named_steps["model"].feature_importances_
    fi_df = (
        pd.DataFrame({"feature": feat_names, "importance": importances})
        .sort_values("importance", ascending=False)
        .head(20)
    )
    fi_df["importance_pct"] = (fi_df["importance"] * 100).round(2)
    fi_df.to_csv(out_dir / "ml_feature_importance.csv", index=False)
    print("Saved sklearn_ml_comparison.csv and ml_feature_importance.csv")


if __name__ == "__main__":
    main()
