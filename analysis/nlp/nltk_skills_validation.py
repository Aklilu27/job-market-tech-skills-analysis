"""NLTK-based Job Title & Skill Tokenization Validation (Week 4)."""

from collections import Counter
from pathlib import Path
import nltk
import pandas as pd


def main() -> None:
    nltk.download("punkt", quiet=True)
    nltk.download("punkt_tab", quiet=True)
    nltk.download("stopwords", quiet=True)
    from nltk.corpus import stopwords
    from nltk.tokenize import word_tokenize

    stop_words = set(stopwords.words("english"))
    df = pd.read_parquet("c:/BigDataProject/dataset/processed/jobs_clean", columns=["job_title", "job_title_short"])

    # Sample 100,000 job titles for NLTK tokenization & keyword frequency validation
    sample_titles = df["job_title"].dropna().sample(n=min(100000, len(df)), random_state=42)
    tokens_counter = Counter()
    for title in sample_titles:
        for tok in word_tokenize(str(title).lower()):
            if tok.isalpha() and len(tok) > 1 and tok not in stop_words:
                tokens_counter[tok] += 1

    out_dir = Path("c:/BigDataProject/power_bi/datasets")
    out_dir.mkdir(parents=True, exist_ok=True)
    top_tokens = pd.DataFrame(tokens_counter.most_common(30), columns=["token", "frequency"])
    top_tokens.to_csv(out_dir / "nltk_title_tokens.csv", index=False)
    print("Top 10 NLTK job title tokens:", top_tokens.head(10).to_dict("records"))


if __name__ == "__main__":
    main()
