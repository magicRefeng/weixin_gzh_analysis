---
schema_version: 1
article_uid: dolphin07:2026-06-16:aec178f9
account: dolphin07
article_title: 试完Superpowers、OpenSpec、Kiro、GStack，SDD五个常识全错了
published_at: '2026-06-16T19:30:00+08:00'
source_url: https://mp.weixin.qq.com/s?__biz=Mzg3NjgyODE2MQ%3D%3D&idx=1&mid=2247484222&sn=6114976a2705d74938e41e1e8bae1d63
article_path: accounts/dolphin07/articles/2026-06/2026-06-16-试完superpowers-openspec-kiro-gstack-sdd五个常识全错了-aec178f9.md
topic: ai-coding
topic_title: AI Coding 工程化与度量
analyzed_at: '2026-12-16T00:20:00+08:00'
ingested_at: '2026-12-16T00:07:49+08:00'
analyzer: workbuddy-manual-init
summary: 半年 SDD 实践后，作者否定 Spec 是 Truth、No Spec No Code 等五条流行常识，主张 AI 出方案、人审关键决策、按任务风险选轻量流程。
key_points:
- 五条常识均有工程反例：Spec 没有编译器与裁判、先写完整 Spec 是瀑布思维、精度与质量倒 U、全量同步维护成本高、工具堆叠流程更重。
- Spec 应只锁 What 层（边界、不变量、验收标准），不锁 How 层（技术选型、实现路径、数据结构），否则压制模型判断。
- 工具选型是不同赌注：Plan Mode 够用，Superpowers 用 token 换纪律，OpenSpec/Kiro/GStack 各有代价；作者认为 Spec 未来更像 AI 的中间表示。
claims:
- key: c1
  kind: conclusion
  statement: “Spec 是 Truth”“No Spec, No Code”等五条 SDD 常识在实践中不成立：Spec 与代码不一致时没有编译器或 CI 报错、缺少裁判机制；先写完整 Spec 再生成代码是在不确定性最高时做最完整承诺，流向应是 AI 出方案、人审关键决策、AI 执行。
  evidence: 文章逐条反驳：Spec 没有类型检查和 pass/fail，只是 opinion；No Spec No Code 被指为瀑布思维复辟；并称半年踩坑后总结出五条反常识。
  confidence: medium
  scope: 作者团队半年 SDD/工具选型实践
  relation: new
  targets: []
  note: 作者立场与经验总结，非对照实验。
- key: c2
  kind: conclusion
  statement: Spec 的精度与代码质量是倒 U 曲线：应在 What 层锁住边界、不变量和验收标准，不应在 How 层锁死技术选型、实现路径、代码结构与数据结构，否则模型只能用约束替代信任、产被压在人自己的认知天花板下。
  evidence: 文中以“写死 Redis SET NX, TTL 5s”对比“同一用户同一房间的请求必须串行”为例，说明过度约束如何把方案压到作者认知范围内，并称代码外的知识应进知识库而非长期维护在 Spec 文档中。
  confidence: medium
  scope: 使用 Coding Agent 的 Spec 编写
  relation: new
  targets: []
  note: ''
- key: c3
  kind: viewpoint
  statement: SDD 工具应按需求选择而非强强联合：Plan Mode 适合轻量确认，Superpowers 以“没有失败测试就没有代码”换取纪律，OpenSpec 的活基线维护成本随需求线性增长，Kiro 将 Spec 绑定到 IDE/Amazon，GStack 是个人七阶段流水线；拼接多套哲学不自洽的流程会先产生协调成本。
  evidence: 文章“选型”章节逐一评估五个工具及“缝合怪”，并提到社区为融合方案引入 15+ 字段状态机与 SHA256 追踪，协调成本高到需要再造工具；未来判断为 Spec 可能变成 AI 中间表示。
  confidence: medium
  scope: 2026 年上半年 SDD 工具生态
  relation: new
  targets: []
  note: 星标数与功能描述为文中当时数据，可能已变化。
claim_effects:
- key: c1
  relation: new
  claim_id: C-010
  targets: []
- key: c2
  relation: new
  claim_id: C-011
  targets: []
- key: c3
  relation: new
  claim_id: C-012
  targets: []
open_questions:
- 五条判断来自个人/团队半年试错，缺少对照实验和样本量；哪些场景仍必须采用重型规范流程需进一步量化。
---

## 文章速览

- **研究问题 / 背景**：团队实践 SDD（Spec-Driven Development）半年后，作者反思圈内流行做法为何没有带来预期提效。
- **方法与材料**：作者基于试用 Superpowers、OpenSpec、Kiro、GStack 等工具和自研流程的踩坑复盘，逐条反驳五条“常识”。

## 核心观点与论证

作者先拆掉五个被当作常识的前提：Spec 没有编译器，代码与 Spec 不一致不会自动报错，因此不能当“真相源”；“没有 Spec 不写代码”等于把最贵的人力放在信息密度最低的从零起草环节，流向应是 AI 出方案、人审关键决策；Spec 越精确并不越好，写死实现路径会把模型压到人的认知天花板；Spec 与代码双重维护成本可达数倍；把多套哲学不自洽的工具缝在一起，协调成本甚至需要再造一套状态机管理。

## 关键结论、数据与事实

- 五条反常识：Spec 非 Truth；No Spec No Code 是瀑布复辟；精度与质量倒 U；完整同步归档得不偿失；流程越严不一定效果越好。
- 建议只锁 What 层（边界、不变量、验收标准），把 How 层留给模型结合架构上下文选择。
- 工具各有取舍：Plan Mode 轻量；Superpowers 用 token 换 TDD 纪律；OpenSpec 活基线维护重；Kiro 将 Spec 放入 IDE；GStack 是个人七阶段流水线。文中提到 Superpowers 约 220K+ Star、GStack 约 96K+ Star（写作时数据）。

## 对团队 / 业务的启示

制定团队 AI 研发规范时，先区分“必须统一的边界/证据”与“应留给执行者判断的实现路径”。不要为了流程完整而要求每个小改动写全量 Spec；按任务风险提供轻量入口，再对高风险任务加独立验证。引入新工具前先问它解决哪类不确定性、与现有事实源是否冲突，避免堆叠流程。

## 局限、争议与待验证

这是作者半年经验的强判断，样本主要来自自身团队，缺少对照组与任务成功率数据。Spec 在强合规、跨团队交接、长周期项目中的价值可能被低估；完全由 AI 先出方案也依赖模型对业务约束的理解。工具生态与模型能力变化快，文中对具体工具的判断可能过期。

## 关联阅读

属于 [AI Coding 工程化与度量](../README.md)。可与本账号后续《SDD 实战上篇/下篇》以及 LoopForge、AIDE 的验证门禁结论互参。
