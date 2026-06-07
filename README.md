# KOL 自动化营销系统搭建

本仓库整理 X 社交平台增长获客系统代码，业务目标是从公开用户资料、历史发文
和互动特征中筛选 Azure AI / Copilot 开发者生态相关 KOL 与潜在客户，并生成
差异化私信文案和触达日志。

## 代码结构

- `src/candidate_scoring.py`：关键词规则、Embedding 向量相似度与综合评分。
- `src/llm_labeling.py`：候选人标签归纳与商业意向字段结构化。
- `src/message_generation.py`：差异化私信与评论文案模板。
- `src/outreach_scheduler.py`：Cookie 会话、频控、随机停顿、账号轮换等触达调度。
- `src/funnel_metrics.py`：Top 候选命中率、有效回复率、意向线索转化率计算。

## 示例指标

样例流程记录 Top 候选人工命中率约 72%，有效回复率 4.8%，意向线索转化率
1.3%。真实 Cookie、账号配置、私信 API、原始用户数据未纳入仓库。
