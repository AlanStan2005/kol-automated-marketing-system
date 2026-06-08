from __future__ import annotations

import pandas as pd

from candidate_scoring import score_candidates
from llm_labeling import heuristic_label
from message_generation import draft_message


def build_audience_pool(candidates: pd.DataFrame, top_n: int = 50) -> pd.DataFrame:
    scored = score_candidates(candidates)
    labels = [heuristic_label(text) for text in scored["profile_text"]]
    scored["role"] = [x.role for x in labels]
    scored["intent"] = [x.intent for x in labels]
    scored["product_fit"] = [x.product_fit for x in labels]
    scored["draft_message"] = [draft_message(x) for x in labels]
    return scored.head(top_n)


def export_outreach_plan(candidates_csv: str, output_csv: str, top_n: int = 50) -> pd.DataFrame:
    candidates = pd.read_csv(candidates_csv)
    plan = build_audience_pool(candidates, top_n=top_n)
    cols = ["handle", "kol_score", "role", "intent", "product_fit", "draft_message"]
    plan[cols].to_csv(output_csv, index=False, encoding="utf-8-sig")
    return plan[cols]


if __name__ == "__main__":
    export_outreach_plan("data/sample/candidates.csv", "outputs/outreach_plan_sample.csv", top_n=10)
