from llm_labeling import AudienceLabel


TEMPLATES = {
    "开发者": "看到你最近关注 {topic}，我们整理了一组 {product} 的开发实践案例，想邀请你试用并反馈。",
    "SaaS 创业者": "你分享的 SaaS 增长和产品工程内容很有启发，{product} 可能适合提升团队开发与部署效率。",
    "企业 IT 决策者": "关注到你讨论企业 AI 落地，{product} 在权限、安全和工程协作上有一些可参考方案。",
    "AI 工具关注者": "看到你持续测评 AI 工具，想分享一组 {product} 的新功能体验，欢迎交流真实反馈。",
}


def draft_message(label: AudienceLabel, topic: str = "AI coding workflow") -> str:
    template = TEMPLATES.get(label.role, TEMPLATES["AI 工具关注者"])
    return template.format(topic=topic, product=label.product_fit)
