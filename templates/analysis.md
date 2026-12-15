---
# 分析暂存模板：复制到 inbox/<account-slug>/<与原文对应的文件名>.analysis.md
# 由分析人或 LLM 依据 prompts/analyze-article.md 填写，再由 ingest 入库。
# 生成后的汇总、索引、账本均由脚本维护，不要手工修改。
schema_version: 1

# ── 专题归属 ────────────────────────────────────────────────
# 已有专题：topic 必须填 taxonomy/topics.yaml 中的 slug，topic_title 填注册表中的 title。
# 新专题：填写新的 slug、title、description（必填），并按需给出 aliases / keywords；
#         ingest 会自动登记专题并创建目录；自动任务会在提交摘要/报告中标注，供人工复核。
topic: ai-coding
topic_title: AI Coding 工程化与度量
# 仅新专题需要以下字段；已有专题可删除或留空：
# topic_description: 用一两句话界定该专题的边界。
# topic_aliases: [同义说法1, 同义说法2]
# topic_keywords: [检索关键词1, 检索关键词2]

# ── 元信息 ─────────────────────────────────────────────────
analyzed_at: "2026-12-15T18:30:00+08:00"
analyzer: "填写分析人或 Agent 名称"
summary: "用一句话写出本文最核心的判断（不超过 80 字，避免空泛）。"
key_points:
  - "3–5 条本文要点，每条只表达一个意思。"
open_questions:
  - "本文未能回答、值得后续文章验证的问题（可为空列表）。"

# ── 结构化结论（账本输入，至少 1 条）──────────────────────
# kind: viewpoint（观点）| conclusion（结论）| fact（事实）| data（数据）| practice（实践）
# confidence: high | medium | low
# relation 与 targets 的语义（targets 必须是账本中已存在的 C-xxx 编号）：
#   new        → 新增独立结论，targets: []
#   supports   → 为已有结论补充证据，targets: [C-xxx, ...]
#   duplicate  → 与已有结论重复（如转载/复述），合并来源，targets: [C-xxx, ...]
#   supersedes → 新证据推翻或更新旧结论，写新结论并替代旧结论，targets: [旧编号...]
#   conflicts  → 与已有结论冲突且尚未定论，写本方结论并标记双方为争议，targets: [对方编号...]
claims:
  - key: c1
    kind: conclusion
    statement: "一条独立、可核验、脱离上下文也能读懂的结论。"
    evidence: "支撑该结论的原文依据（数据、案例、引文或论证链），不要空泛复述。"
    confidence: high
    scope: "结论成立的条件、样本或适用边界。"
    relation: new
    targets: []
    note: ""
  # - key: c2
  #   kind: data
  #   statement: "……"
  #   evidence: "……"
  #   confidence: medium
  #   scope: "……"
  #   relation: supports
  #   targets: [C-001]
  #   note: "补充了 2026 年某团队的样本。"
---

## 文章速览

- **研究问题 / 背景**：作者试图回答什么？在什么背景下？
- **方法与材料**：案例、数据、实验或经验来源是什么？

## 核心观点与论证

按文章结构梳理主要观点及其论证链，标出关键假设。不要只做段落缩写。

## 关键结论、数据与事实

展开说明本文最重要的结论、数据和事实，注明口径、样本与限制条件（与 front matter 中的 claims 保持一致）。

## 对团队 / 业务的启示

结合研发管理、AI Coding 提效或工程实践，说明可借鉴之处、落地前提与不适用场景。

## 局限、争议与待验证

指出文章的证据缺口、利益相关、可能过时的判断，以及需要后续文章验证的问题。

## 关联阅读

与已有专题结论、其他分析或外部资料的关联（如有）。
