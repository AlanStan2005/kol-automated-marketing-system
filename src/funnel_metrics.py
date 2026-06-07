import pandas as pd


def funnel_summary(log: pd.DataFrame) -> dict:
    contacted = len(log)
    replied = int(log["replied"].sum())
    qualified = int(log["qualified_lead"].sum())
    return {
        "contacted": contacted,
        "reply_rate": replied / contacted if contacted else 0,
        "qualified_conversion_rate": qualified / contacted if contacted else 0,
    }


def top_hit_rate(reviewed: pd.DataFrame) -> float:
    return reviewed["manual_hit"].mean()
