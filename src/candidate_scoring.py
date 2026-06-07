import numpy as np
import pandas as pd
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity


TARGET_TOPICS = [
    "azure ai", "copilot", "developer tools", "saas founder",
    "enterprise ai", "data analytics", "github actions"
]


def keyword_score(text: str, topics=None) -> float:
    topics = topics or TARGET_TOPICS
    low = str(text).lower()
    return sum(1 for k in topics if k in low) / max(1, len(topics))


def embedding_topic_score(df: pd.DataFrame, text_col="profile_text") -> np.ndarray:
    corpus = df[text_col].fillna("").tolist() + [" ".join(TARGET_TOPICS)]
    vec = TfidfVectorizer(ngram_range=(1, 2), min_df=1)
    matrix = vec.fit_transform(corpus)
    return cosine_similarity(matrix[:-1], matrix[-1]).ravel()


def score_candidates(df: pd.DataFrame) -> pd.DataFrame:
    out = df.copy()
    out["keyword_score"] = out["profile_text"].map(keyword_score)
    out["topic_fit_score"] = embedding_topic_score(out)
    out["engagement_score"] = np.log1p(out["followers"]) * 0.55 + np.log1p(out["avg_interactions"]) * 0.45
    out["engagement_score"] = out["engagement_score"] / max(out["engagement_score"].max(), 1)
    out["kol_score"] = 0.45 * out["topic_fit_score"] + 0.25 * out["keyword_score"] + 0.30 * out["engagement_score"]
    return out.sort_values("kol_score", ascending=False)
