# 工程工作流

本项目面向开发者生态增长获客，核心不是简单批量发广告，而是把“目标人群识别、个性化触达、
频控调度和漏斗回收”串成可复用系统。

## 1. 候选人采集

数据源包括公开 bio、发文内容、粉丝数、互动数、发布时间和关注关系等字段。原始参考脚本位于
`reference_scripts/twitter_growth_reference/`，覆盖关键词搜索、KOL 采集、KOL 新帖监控和私信触达。

## 2. 目标人群筛选

候选人经过三层筛选：

1. 关键词粗筛：`Azure AI`、`Copilot`、`developer tools`、`enterprise AI`、`data analytics` 等。
2. 向量匹配：将 bio、历史帖子和产品主题转成向量，计算 topic fit score。
3. LLM 标签归纳：识别开发者、SaaS 创业者、企业 IT 决策者、AI 工具测评博主等角色。

综合分数由 `topic_fit_score`、`keyword_score`、`engagement_score` 和 `commercial_intent_score` 加权形成。

## 3. 个性化私信生成

LLM 输入候选人的角色、近期内容和产品 fit，输出差异化私信。文案遵循三点：

- 引用对方公开内容中的真实兴趣点；
- 明确说明 Azure AI / Copilot / developer tools 的相关价值；
- 避免重复、夸张或机械化表达。

## 4. 触达调度与风险控制

系统通过 Cookie 会话、随机停顿、账号轮换、每日 quota、失败重试和触达日志降低批量行为风险。
相关实现位于 `full_delivery/x_auto_marketing_final/x_auto_marketing/`。

## 5. 漏斗指标

触达日志被整理为：

- contacted：完成触达人数；
- replied：有效回复人数；
- qualified_lead：有明确试用、合作或进一步沟通意向的线索；
- reply_rate：有效回复率；
- qualified_conversion_rate：意向线索转化率。

样例指标见 `outputs/funnel_summary.csv`。
