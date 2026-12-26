---
schema_version: 1
article_uid: dolphin07:2026-12-25:11c17097
account: dolphin07
article_title: AI Native SDLC：Agent 应按组织边界拆分，还是按执行效能拆分？
published_at: '2026-12-25T07:00:00+08:00'
source_url: https://mp.weixin.qq.com/s/IJER8plRQffk2LieEYpO8Q
article_path: accounts/dolphin07/articles/2026-12/2026-12-25-ai-native-sdlc-agent-应按组织边界拆分-还是按执行效能拆分-11c17097.md
topic: ai-coding
topic_title: AI Coding 工程化与度量
analyzed_at: '2026-12-26T10:40:00+08:00'
ingested_at: '2026-12-26T10:02:03+08:00'
analyzer: WorkBuddy 自动任务
summary: Agent 架构应按组织责权、全局效能、智能执行三维度选择：完整需求产研测分域 Multi Agent，责任域内 Single Agent+Skills 连续执行，只引入能解释其价值的执行边界。
key_points:
- 选型三维度：组织责权定义硬约束、全局效能定义目标、智能执行解释拆分收益，顺序是约束优先、收益其次、复杂度最后。
- 共享 Workspace 解决工程状态连续性而非认知上下文无损传递；拆分只有在并行增益或独立验证质量增益时才成立。
- Nexum 默认拓扑为产品、研发、测试分域，研发内部保持方案与编码连续执行，Sub Agent 按需引入；默认不需要 PM Agent。
- 双层 Loop（节点内 Agent Loop + 跨节点 Workflow Loop）配合 Artifact 与 Stage Contract，让 Agent 声明完成不等于节点通过。
claims:
- key: c1
  kind: conclusion
  statement: Agent 架构选型应按组织责权、全局效能、智能执行三个维度展开：先明确不可妥协的责权与审批边界，再以相同质量与治理约束下的端到端交付周期、验收通过率、全链路消耗和人工干预成本衡量拆分净收益，最后从并行增益与独立验证质量增益两方面判断 Multi Agent 是否创造价值。
  evidence: 第 02 节将选型收敛为组织责权、全局效能、智能执行三个维度，并给出按约束优先、收益其次、复杂度最后的决策表，列出“存在必须隔离的责权/审批/验收”“任务可解耦”“独立验证具有明确质量价值”“没有明确拆分收益保持 Single Agent”等六类条件与推荐架构。
  confidence: medium
  scope: AI Native SDLC 中产品、研发、测试阶段 Agent 拓扑设计；作者基于 Nexum 实践的架构推理，非对照实验结论
  relation: supports
  targets:
  - C-064
  note: 补充了 Nexum 实践中的三维度决策方法与约束优先顺序，与 C-064 的 Multi-Agent 拆分条件方向一致。
- key: c2
  kind: conclusion
  statement: 共享 Workspace 只能解决工程状态连续性，不能无损传递执行过程中形成的认知上下文；拆分 Multi Agent 本质是用上下文损失与协作成本换取独立执行收益，认知连续性也不总有利，错误假设会被连续沿用。
  evidence: 文章第 01 节指出共享 Workspace 可让多个 Agent 读取同一份 PRD、设计方案、代码与测试报告，但不能传递“为什么选择某个方案、排除了哪些选项、有哪些尚未显式记录的约束”；即使传完整对话也需重新理解，且原 Agent 建立错误业务假设时会继续沿同一方向执行。
  confidence: medium
  scope: 多 Agent 协作与交接设计；一般性架构判断，非量化测量
  relation: new
  targets: []
  note: ''
- key: c3
  kind: conclusion
  statement: Nexum 的默认 SDLC 拓扑为产品、研发、测试分域 Multi Agent，研发内部尽量保持方案设计与编码的 Single Agent 连续执行，仅按需引入 Sub Agent；默认不设 PM Agent，由 Workflow 负责状态推进、条件回退与人工 Gate，Agent 负责执行与不确定性判断。
  evidence: '第 03 节给出“完整需求: 产品 → 研发 → 测试”“全栈、多仓需求: 研发 Agent 跨仓连续执行”“大型可解耦需求: 研发 Agent + 并行 Sub Agents”等场景拓扑表；第 04 节第 4 点明确“是否还需要一个 PM Agent？我的选择是，默认不需要”，由 Workflow 按契约与 Evidence 推进、回退或暂停。'
  confidence: medium
  scope: Nexum 架构设计与作者团队实践；场景表为选型建议而非已完成的对照评测
  relation: supports
  targets:
  - C-033
  - C-064
  note: 与 C-033“统一工程契约而非统一研发路径”和 C-064“按信号拆分”一致，补充了 Nexum 中责任域内不拆分的理由（技术方案/代码/接口/自测高度耦合）。
- key: c4
  kind: practice
  statement: 多 Agent 交付可采用双层 Loop 与 Stage Contract：节点内 Agent Loop 调用工具、自验证并修复，跨阶段 Workflow 依据 Input/Output/Verification/Transition 契约、Evidence 与人工 Gate 推进或回退；Agent 声明完成不等于节点通过，上游修改后下游产物与证据需重新验证。
  evidence: 第 04 节第 1-3 点给出 Agent Loop（节点内自验证）与 Workflow Loop（跨节点推进/回退/暂停）的分工；Stage Contract 四要素 Input/Output/Verification/Transition；并强调“Agent 声明任务完成，不等于节点已经通过；存在产物，也不等于产物通过验收”，上游修改时依赖旧版本的下游产物应重新验证。
  confidence: medium
  scope: 企业级 Coding Agent 编排与工作流设计；最小契约示例为解释机制之用
  relation: new
  targets: []
  note: ''
- key: c5
  kind: viewpoint
  statement: AI Native SDLC 的演进方向不是把传统组织结构简单数字化，也不是把所有工作交给单一超级 Agent，而是以工程契约为底座、按任务特征与模型能力灵活调整执行拓扑的研发体系。
  evidence: “写在最后”指出“AI Native SDLC 不应该是传统组织结构的简单数字化，也不是将所有工作交给一个超级 Agent”，并总结“组织定义责任边界，工程定义协作契约，任务决定 Agent 的执行边界”；第 03 节称“人类的专业分工，不应该成为 AI 全栈交付的能力上限”。
  confidence: medium
  scope: AI Native 研发体系设计观点；作者立场性表达，未给量化证据
  relation: supports
  targets:
  - C-061
  - C-062
  note: 与 C-061/C-062 关于“企业需组织 Agent 完成交付的工程体系”的判断同向，补充了执行拓扑随任务调整的观点。
claim_effects:
- key: c1
  relation: supports
  claim_id: null
  targets:
  - C-064
- key: c2
  relation: new
  claim_id: C-095
  targets: []
- key: c3
  relation: supports
  claim_id: null
  targets:
  - C-033
  - C-064
- key: c4
  relation: new
  claim_id: C-096
  targets: []
- key: c5
  relation: supports
  claim_id: null
  targets:
  - C-061
  - C-062
open_questions:
- 文中不同拓扑的场景适配表是架构选型建议，尚未给出端到端交付周期、返工次数与 Token 消耗的对照评测数据。
- DeepSeek/Coding Agent 能力再上一代后，产研测分域拓扑的收益是否仍成立。
---

## 文章速览

- **研究问题 / 背景**：软件研发走向 AI Native 后，一条完整 SDLC 链路应该按组织角色拆成多 Agent，还是在责任域内用 Single Agent + Skills 连续执行？作者称这是业界两种看似矛盾的思路（数字员工 vs Anthropic 的最小必要复杂度）。
- **方法与材料**：基于 Nexum 的架构设计与“用 Nexum 开发 Nexum”的自举实践，从组织责权、全局效能、智能执行三个维度推导选型，并给出双层 Loop、Artifact、Stage Contract 等工程实现；文中场景适配表自述为架构建议而非对照评测结论。

## 核心观点与论证

1. **两种路线的真实差异在执行边界**：方案 A（按角色拆分 Multi Agent）与方案 B（Single Agent + Dynamic Skills）可以有相同的 SDLC、规范、门禁与产物，差别在于智能执行状态是否连续、谁承担独立判断与协作责任。作者要求区分组织角色、Skill、Agent 执行单元三个概念。
2. **共享 Workspace 无法消除协作成本**：它解决的是工程状态连续性，不是认知上下文的“无损传递”。这同时说明 Multi Agent 需要完整的产物与证据，而不只是最终结论。
3. **选型不是等权打分**：组织责权是约束（不可妥协），全局效能是目标，智能执行解释拆分价值。文章把 Multi Agent 的收益归结为“并行增益”（任务真正解耦）与“质量增益”（独立上下文与验证目标减少自我确认偏差），并提醒上下文窗口不足可用压缩/渐进加载/持久化解决，不应把容量约束升级成长期架构原则。
4. **Nexum 的选择**：产品与研发值得拆分（PRD 有独立业务价值且是共同契约），研发内部高度耦合应连续执行，测试是独立节点还是 Sub Agent 取决于是否承担独立验收；默认不设 PM Agent。
5. **工程实现**：节点内自验证 + 跨节点 Workflow 契约推进/回退；`.harness` 目录持久化阶段产物与验证证据；简单场景不必为形式生成全部文档，并行执行可用文件边界或 Worktree 隔离并在受控集成点合并。

## 关键结论、数据与事实

- 三维度决策表（约束优先、收益其次、复杂度最后）与六类场景推荐拓扑见第 02、03 节；作者明确表中是“架构适配与选型建议，并不是已经完成对照评测的效能结论”。
- **双层 Loop**：Agent Loop 处理节点内部技术问题，Workflow Loop 处理超出责任域的依赖与治理问题；测试发现实现缺陷退回研发，需求歧义退回产品澄清。
- **Stage Contract** 四要素：Input、Output、Verification、Transition；Agent 以结构化结果上报（示例中 `outcome: REWORK` 等字段），Workflow 只验证结构、必要产物、证据版本与流转合法性，不读取完整对话。
- 作者给出的原则句包括：“Agent 声明任务完成，不等于节点已经通过”“让 AI 处理不确定性，让程序管理确定性，让人保留不可委托的决策权”。

## 对团队 / 业务的启示

- 先列团队不可让渡的责权、审批与验收边界，再决定哪些阶段需要独立 Agent；不要为了角色名称造 Agent，独立验收应由 Workflow 或授权人控制结果。
- 评价拆分收益应以端到端交付周期、验收通过率、全链路 Token 消耗与人工干预成本为准，而不是单 Agent 速度或局部产出；这也是团队做 AI Coding 度量时可直接借用的指标组。
- 交接物应包含决策依据、未解决问题与验证证据；Workflow 只读结构化结果与版本化证据，避免把完整对话当事实来源。
- 落地前提：需要持久化 Workspace、结构化 Stage Contract 与可验证的 Evidence 体系；对高度耦合的小任务强拆 Multi Agent 反而增加成本。

## 局限、争议与待验证

- 场景适配表与选型决策表均为作者架构推理，文章说未来需用同类真实任务做对照评测，验证端到端交付周期、验收通过率、Token 消耗、返工次数与人工干预。
- 作者是 Nexum 的实践者，存在利益相关；其结论主要来自单一组织与单一平台的自举实践。
- 当模型能力进一步增强时，产品/研发/测试分域的必要性是否变化，文中未回答。
- “Anthropic 多 Agent 研究系统收益不能直接外推到软件研发”提示研究场景与研发场景的口径差异。

## 关联阅读

- 同系列《企业级 Spec Coding：从个体 AI 提效到组织工程能力》《企业级 AI Native SDLC 实战（一）》等已归档在 `accounts/dolphin07/articles/2026-12/`。
- 专题内 C-064（Multi-Agent 拆分的三类信号）、C-033（统一工程契约而非统一路径）、C-061/C-062（工程体系而非平台）与本篇高度相关。
