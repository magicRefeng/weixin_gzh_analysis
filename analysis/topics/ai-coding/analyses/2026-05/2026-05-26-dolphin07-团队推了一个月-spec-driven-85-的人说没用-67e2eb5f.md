---
schema_version: 1
article_uid: dolphin07:2026-05-26:67e2eb5f
account: dolphin07
article_title: 团队推了一个月 Spec Driven，85% 的人说没用
published_at: '2026-05-26T21:27:24+08:00'
source_url: https://mp.weixin.qq.com/s?__biz=Mzg3NjgyODE2MQ%3D%3D&idx=1&mid=2247484124&sn=e4656f0565a2effce0e59d711bbd7833
article_path: accounts/dolphin07/articles/2026-05/2026-05-26-团队推了一个月-spec-driven-85-的人说没用-67e2eb5f.md
topic: ai-coding
topic_title: AI Coding 工程化与度量
analyzed_at: '2026-12-16T00:35:00+08:00'
ingested_at: '2026-12-16T00:20:50+08:00'
analyzer: workbuddy-manual-init
summary: 作者团队一个月问卷显示约 60% 放弃 Spec、25% 形式补写、15% 认真执行却最慢；根因是 Spec 不可验证、试错成本下降、强模型注意力被格式挤压与过时 Spec 静默腐败。
key_points:
- 三种行为模式：约 60% 放弃 Spec 直接用 Plan Mode 效率最高；25% 形式 Spec 持平；15% 认真执行最低。
- 五个根因：Spec 非 Truth、试错成本降三个数量级、重 Spec 挤占 reasoning budget、过时 Spec 静默腐败、Spec 作为人工预处理层已过时。
- 作者主张不写 Spec≠没有约束：用运行时、测试与可量化结果等机器可验证证据替代；保留必要边界。
claims:
- key: c1
  kind: data
  statement: 作者团队推行 Spec Driven 一个月后出现三种行为模式：约 60% 放弃 Spec、直接用 Plan Mode，效率最高；约 25% 写形式 Spec（先写代码再回补），效率持平；约 15% 严格按流程，效率最低。标题所称“85% 的人说没用”对应绝大多数人对该流程的负面反馈。
  evidence: 文章第一节“数据先行”给出三种行为模式占比表（~60%/~25%/~15%）与效率排序，并称问卷收上来所有人沉默；作者据此认为不是执行问题而是范式结构性缺陷。
  confidence: medium
  scope: 作者团队一个月 Spec Driven 推行
  relation: new
  targets: []
  note: 问卷样本、测量口径未披露。
- key: c2
  kind: conclusion
  statement: Spec Driven 失效的五个根因：Spec 不是可机器验证的 Truth（不能像 Runtime/Test/Outcome 一样自证，下游验证无法省）；AI 让试错成本降三个数量级（2020 写错重来 2–4 天 vs 2026 重新生成约 30 秒），预先写 Spec 的经济学前提反转；重 Spec 挤占强模型 reasoning budget；过时 Spec 静默腐败不可观测；Spec 本质是人工预处理层，模型原生已填补上下 window、规划与指令遵循缺口。
  evidence: 文章第二节逐条列出五根因：Spec 无自证能力；试错成本对比（2–4 天 vs 30 秒、花 4 小时写 Spec 避免 30 秒修复 ROI=-99.8%）；Observed 模型把 token 花在满足 Spec 格式；过时 Spec 是“过期药品”；2023 痛点与 2026 模型原生能力对照表。
  confidence: medium
  scope: 作者团队及 2026 年强模型使用场景
  relation: new
  targets: []
  note: 数据与“2026 模型”描述带时效性与作者立场。
- key: c3
  kind: practice
  statement: 作者认为不写 Spec 不等于没有约束：应以可运行代码、测试与可量化结果等机器验证作为主要控制；并在必要时才写 Spec（文章保留“什么时候还需要写”的边界与给 Leader 的行动建议）。
  evidence: 文章第四节标题“不写 Spec，怎么保证 AI 不乱来”、第五节“边界：什么时候还需要写”与“给 Leader 的三条行动建议”构成替代方案。
  confidence: medium
  scope: 研发流程与 AI Coding 规范设计
  relation: new
  targets: []
  note: 具体建议细节需阅原文后半段；此处为摘要级。
claim_effects:
- key: c1
  relation: new
  claim_id: C-045
  targets: []
- key: c2
  relation: new
  claim_id: C-046
  targets: []
- key: c3
  relation: new
  claim_id: C-047
  targets: []
open_questions:
- 问卷样本量、问题设计与效率测量口径未披露；“85% 说没用”为标题/问卷概括，需谨慎外推。
---

## 文章速览

- **研究问题 / 背景**：团队推行 Spec Driven 一个月，开发者用脚投票，认真按流程的人效率最低——问题出在哪？
- **方法与材料**：作者团队问卷与行为数据（三类使用模式占比），结合 2024 与 2026 模型能力变化做经济学分析。

## 核心观点与论证

作者先给行为分布：60% 放弃 Spec 用 Plan Mode 最快，25% 形式主义补写持平，15% 认真执行最慢。若问题只是执行不到位，认真的人应该最有效，因此作者判断是范式结构性缺陷。随后列出五根因：Spec 没有 Runtime/Test 那样的机器自证能力；AI 重新生成只需约 30 秒，4 小时写 Spec 防错的保险逻辑不再成立；强模型被重 Spec 的格式要求分散 reasoning budget，生成套话多于思考；过时 Spec 不报错却持续误导 Agent；Spec 本质是给弱模型做的人工预处理层，2026 年模型在上下文、规划与指令遵循上的原生能力已填平旧缺口。作者进而主张用测试、运行时与量化结果做约束，只在确实需要的边界写 Spec。

## 关键结论、数据与事实

- 行为分布：约 60% 放弃（最快）/25% 形式 Spec（持平）/15% 认真执行（最低）。
- 试错成本对比：2020 错误重来 2–4 天；2026 AI 重新生成约 30 秒；作者算“花 4 小时写 Spec 防 30 秒修复”ROI=-99.8%（示例性计算）。
- 五个根因：不可验证、试错经济学反转、reasoning budget 被占、过时 Spec 毒药、人工预处理层过时。
- 替代：不写 Spec≠无约束，以机器可验证结果为主，保留必要边界。

## 对团队 / 业务的启示

不要用“认真执行率”证明 Spec 流程有效，应先测返工/交付周期与开发者自选择行为。若模型已能稳定遵循简短意图，可先默认轻量 Plan Mode，把精力投入自动化测试、运行时反馈与评测；仅在合规、跨团队接口、高风险变更等边界使用显式 Spec。推行新流程前做小范围试点与对照，避免全员强制。

## 局限、争议与待验证

问卷样本与效率口径未披露，“85%”是标题化概括；作者可能以“效率=最快完成”作单一指标，忽略维护性、审计与知识沉淀。五根因中“强模型不需要 Spec”是时效性很强的判断，受模型版本与任务复杂度影响；完全否定 Spec 对高合规场景可能过于激进。

## 关联阅读

属于 [AI Coding 工程化与度量](../README.md)；与《AI 让每个人提效 10 倍》《用 Spec 驱动 AI 编程半年》《编码提速 10 倍，交付只快 13%》同系列，可与《Claude Code 删系统提示词》的规则折旧结论互参。
