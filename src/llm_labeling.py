from dataclasses import dataclass


@dataclass
class AudienceLabel:
    role: str
    intent: str
    product_fit: str
    evidence: str


def heuristic_label(profile_text: str) -> AudienceLabel:
    text = profile_text.lower()
    if "founder" in text or "startup" in text:
        role = "SaaS 创业者"
    elif "developer" in text or "github" in text:
        role = "开发者"
    elif "enterprise" in text or "cio" in text:
        role = "企业 IT 决策者"
    else:
        role = "AI 工具关注者"

    intent = "高" if any(k in text for k in ["copilot", "azure ai", "agent", "llm"]) else "中"
    product_fit = "Azure AI / Copilot" if intent == "高" else "Developer Tools"
    return AudienceLabel(role=role, intent=intent, product_fit=product_fit, evidence=profile_text[:120])


def build_llm_prompt(profile_text: str) -> str:
    return (
        "请根据用户 bio、历史发文和互动内容，输出 role、intent、product_fit、evidence 四个字段。"
        f"\n用户资料：{profile_text}"
    )
