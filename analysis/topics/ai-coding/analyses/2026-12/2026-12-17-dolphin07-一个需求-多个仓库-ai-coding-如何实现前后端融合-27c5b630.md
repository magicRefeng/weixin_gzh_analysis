---
schema_version: 1
article_uid: dolphin07:2026-12-17:27c5b630
account: dolphin07
article_title: 一个需求，多个仓库：AI Coding 如何实现前后端融合？
published_at: '2026-12-17T19:10:00+08:00'
source_url: https://mp.weixin.qq.com/s?__biz=Mzg3NjgyODE2MQ%3D%3D&idx=1&mid=2247484757&sn=e10a3e64f35796966a66084d940b7732
article_path: accounts/dolphin07/articles/2026-12/2026-12-17-一个需求-多个仓库-ai-coding-如何实现前后端融合-27c5b630.md
topic: ai-coding
topic_title: AI Coding 工程化与度量
analyzed_at: '2026-12-19T07:12:00+08:00'
ingested_at: '2026-12-19T06:45:44+08:00'
analyzer: workbuddy-daily-agent
summary: 前后端融合不必合并仓库：Nexum 用 Space/Task/Workspace 与任务主仓统一多仓任务的 Spec 资产，按同一需求场景验收。
key_points:
- 组织分工可融合但代码仓库不必融合，各仓保留技术栈、权限、Git 流程与发布节奏。
- Nexum 用 Space 沉淀领域知识、Task 定义交付目标、Workspace 装配仓库与执行环境。
- 多仓任务采用任务主仓模式归集 Spec、设计、验证报告与 Trace，各仓仍独立提交与交付。
- 单仓 PR 合入只代表该仓进度，跨仓任务需用统一 Task ID 归集证据并按同一份 Spec 验收。
- 专业工程知识不能因技能壁垒降低而降级，跨仓验收要回到同一个用户场景。
claims:
- key: c1
  kind: conclusion
  statement: 前后端融合改变的是组织分工而不是代码仓库边界：各工程仍可保留独立技术栈、权限体系、Git 工作流与发布节奏，不应为适配 Agent 大规模重构既有代码资产，而应让 AI Native 研发基础设施适配现有工程体系。
  evidence: 01 节称传统专业化分工源于人的能力边界与认知负荷，Agent 降低壁垒后研发人员可从负责局部走向负责完整需求；但“前后端融合，并不意味着企业需要将所有代码迁移到一个 Monorepo”，各工程可保留独立技术栈、权限体系、Git 工作流与发布节奏；并明确“我们不应该为了适配 Agent，而大规模重构企业已有的代码资产”。
  confidence: medium
  scope: 作者推动前后端融合的团队与 Nexum 设计（第一人称经验）
  relation: new
  targets: []
  note: ''
- key: c2
  kind: practice
  statement: Nexum 用 Space、Task、Workspace 三个粒度组织多仓研发环境：Space 沉淀业务领域下的工程与知识，Task 定义本次研发目标，Workspace 按任务需要装配相关仓库与执行环境；同一 Space 内不同仓库可各自保留 AGENTS.md 与测试命令。
  evidence: 02 节指出企业内部面对的不只是两个代码目录，而是包含多个工程项目、业务知识、技术规范和历史经验的业务系统，因此引入 Space、Task 与 Workspace：Space 沉淀长期知识，Task 定义交付目标，Workspace 承载本次执行；并举例同一 Space 里全栈仓 nexum-next 与协议仓 nexum-spec 各有自己的 AGENTS.md 和测试命令。
  confidence: medium
  scope: Nexum 工程环境设计（2026-12 文章描述）
  relation: new
  targets: []
  note: ''
- key: c3
  kind: practice
  statement: 多仓 Spec Coding 选择任务主仓模式（Primary Repository）：每个任务选择一个主仓统一归集 Spec、设计方案、验证报告与 Trace Log，关联仓保留自己的代码与 Git 交付流程；Space 可设默认主仓、任务可重选并由 Agent 推荐、研发确认，同时复用 Git 的版本管理、Diff、Review 与追溯，不另建复杂资产版本系统。
  evidence: 03 节比较多仓工程资产三种方案后选择任务主仓模式：每个任务选择一个主仓统一归集本次任务工程资产，其他关联仓库保留自己的代码与 Git 交付流程；三个关键点为 Space 设默认主仓且任务可重选（Agent 推荐、研发人员确认）、任务资产统一而专业规约独立、复用 Git 而不重新发明 Git；并说明主仓模式需考虑跨仓访问权限，大体量原始 Trace Log 不适合全部存入 Git。
  confidence: medium
  scope: Nexum Primary Repository 设计与 Spec Starter Kit 兼容说明
  relation: new
  targets: []
  note: ''
- key: c4
  kind: conclusion
  statement: 多仓任务中单个仓库的 PR 合入只代表该仓进度，即使各仓 PR 都合入也还要按同一份 Spec 验收整个需求；各仓遵循自己的 Commit、PR、Review 与 CI，通过统一 Task ID 归集代码变更、版本信息和验证证据。
  evidence: 'Step 3 称各仓库仍遵循自己的 Commit、PR 与 Review 机制，通过统一 Task ID 归集代码变更、版本信息和验证证据；以 ADR-096 为例，协议仓 nexum-spec 的 PR #84 已合入而主仓 nexum-next 的 PR #112 仍在审批，任务进度停在“1/2 仓已合入”，并指出“一个 PR 合入，只能说明一个仓库的进度。即使两个仓库都合入了，还要按同一份 Spec 验收整个需求”。'
  confidence: medium
  scope: Nexum 跨仓任务 ADR-096 实例（nexum-next 主仓、nexum-spec 副仓）
  relation: new
  targets: []
  note: ''
- key: c5
  kind: conclusion
  statement: 前后端融合不意味着专业工程标准降低：当前端研发借助 Agent 修改后台资金系统时，Agent 仍需理解幂等、资金一致性、补单与对账等后台研发标准；人的技能壁垒降低后，专业工程知识反而需要更充分地沉淀与供给。
  evidence: 02 节举例：前端研发人员借助 Agent 修改后台资金系统，Agent 依然需要理解幂等、资金一致性、补单与对账等后台研发标准；并总结“人的技能壁垒降低了，专业工程知识反而需要更充分地沉淀和供给”“前后端融合，不意味着专业工程标准的降低”。
  confidence: medium
  scope: 前后端融合后的企业后台研发场景（作者举例）
  relation: new
  targets: []
  note: ''
- key: c6
  kind: practice
  statement: 跨仓需求的验收应回到同一个用户场景：作者以订单“取消”按钮为例，把支付回调与取消并发时的订单状态与页面提示写进前后端共用的 Spec，联调时沿用户刚才的操作路径走一遍，检验两个仓库的改动能否配合。
  evidence: “写在最后”假设给订单加“取消”按钮：Agent 可同时改前端页面和后台接口，但用户点取消时支付回调也到达，订单该算什么状态、页面怎么提示；作者会把这个场景写进前后端共用的 Spec（如支付先成功、后台拒绝取消，页面刷新为“已支付”并说明原因），联调时沿用户操作走一遍检验两个仓库改动能否配合，并总结“代码可以分仓提交，验收要回到同一个用户场景”。
  confidence: medium
  scope: 作者给出的跨仓验收示例方法
  relation: new
  targets: []
  note: ''
claim_effects:
- key: c1
  relation: new
  claim_id: C-075
  targets: []
- key: c2
  relation: new
  claim_id: C-076
  targets: []
- key: c3
  relation: new
  claim_id: C-077
  targets: []
- key: c4
  relation: new
  claim_id: C-078
  targets: []
- key: c5
  relation: new
  claim_id: C-079
  targets: []
- key: c6
  relation: new
  claim_id: C-080
  targets: []
open_questions:
- 任务主仓模式下的跨仓访问权限与大体量 Trace Log 存储问题，文中称按需解决，尚无容量与权限模型细节。
- 多仓协同的验收延迟、各仓 PR 排队与主仓单点瓶颈如何度量，缺少对照数据。
- 非 Nexum 的自研/第三方 Coding Agent 是否能复用同一任务主仓与统一 Task ID 约定？
---

## 文章速览

- **研究问题 / 背景**：当 Coding Agent 让一个工程师可以独立完成整个需求的前后端开发，而企业代码仓库、技术栈、权限与发布体系仍按原有方式组织时，AI Coding 的工程环境应如何支持“一个需求、多个仓库”？
- **方法与材料**：作者结合 Nexum 的工程设计与一次真实跨仓任务（主仓 nexum-next、副仓 nexum-spec，ADR-096），说明多仓研发环境、任务资产归属和交付完成判定；属于第一人称工程实践，未给出效率对照数据。

## 核心观点与论证

文章反对把“前后端融合”直接等价为“把所有代码迁进一个 Monorepo”。人的职能边界可以打破，但代码的工程边界应保留：各工程继续拥有独立技术栈、权限体系、Git 工作流与发布节奏，AI Native 基础设施应适配既有工程资产，而不是让企业先大规模重构。

多仓协作的难点被拆成两层：研发环境如何组织，以及任务资产放在哪里。前者用 Space（业务领域工程与知识）、Task（本次目标）、Workspace（本次执行装配）区分长期知识与即时执行；后者比较三种资产方案后选择任务主仓模式——每个任务选一个主仓归集 Spec、设计方案、验证报告与 Trace Log，关联仓保持自己的代码与交付流程，并尽可能复用 Git 的版本、Diff、Review 与追溯能力。

在交付判定上，作者强调仓库交付与需求验收不是同一层：各仓独立提交、发起 PR、跑 CI，通过统一 Task ID 汇总证据；一个仓库的 PR 合入只是该仓进度，整个需求仍要按同一份 Spec 验收，并回到用户场景联合验证。

## 关键结论、数据与事实

- **不合并仓库**：前后端融合保留各工程技术栈、权限、Git 工作流与发布节奏，不为适配 Agent 重构代码资产。
- **三级环境模型**：Space 沉淀长期知识，Task 定义交付目标，Workspace 按任务装配仓库与执行环境；同 Space 内不同仓库可有各自 AGENTS.md 与测试命令。
- **任务主仓模式**：主仓统一归集任务工程资产，关联仓独立交付；Space 可设默认主仓，任务可重选（Agent 推荐、研发确认）；复用 Git 而非自建版本系统；需考虑跨仓访问权限，原始 Trace Log 不宜全部进 Git。
- **实例**：ADR-096 中协议仓 PR #84 已合入、主仓 PR #112 待审批，进度显示“1/2 仓已合入”；跨仓代码改动集共 5 个文件，其中 4 处在主仓；这说明单 PR 合入只代表单仓进度。
- **专业知识供给**：前端借助 Agent 改资金后台，仍需后台幂等、资金一致性、补单与对账标准，专业工程标准不能降级。
- **验收场景**：订单取消与支付回调并发时，把状态与页面提示写入共用 Spec，并沿用户操作路径跨仓联调。

## 对团队 / 业务的启示

- 推进全栈融合前先区分“组织边界”和“工程边界”：可以先调整任务分配与责任范围，不必先做 Monorepo 迁移。
- 多仓任务需要明确任务主仓与资产归集规则，否则 Spec、验证报告与 Trace 会散落在多个仓库；主仓选择可由 Agent 推荐、人确认，并允许按任务切换。
- 交付看板不应以“PR 已合并数”等同于需求完成；应以统一 Task ID 关联各仓 PR、CI 与验证证据，并保留需求级验收。
- 专业规约应随仓库保留并跨仓供给，全栈化不意味着用通用 Prompt 替代后台资金、幂等等领域约束。
- 跨仓联调测试应写用户级业务场景（如支付回调与取消并发），而不是只验证单仓接口。

## 局限、争议与待验证

- 文章是作者对其参与的 Nexum 项目的设计与经验总结，不是对照实验；缺少多仓模式与 Monorepo/多目录模式在交付周期、缺陷率上的量化比较。
- 跨仓访问权限、Trace Log 体积与存储成本被承认为待解决问题，尚无具体权限模型与容量数据。
- 统一 Task ID 与“按同一份 Spec 验收”依赖各仓 PR/CI 流程接入，未接入或使用不同托管平台时如何归集未展开。
- 任务主仓由 Agent 推荐、人确认，推荐错误或中途切换主仓的开销未讨论。

## 关联阅读

- 专题「AI Coding 工程化与度量」结论 C-026（Verification 不能由生成者自证）、C-037（Nexum 五阶段交付流与人工确认）。
- 同期 dolphin07 文章《技术管理｜2026 AI Coding研发范式升级与 2027 AI Native 规划》提出纵向融合由模块负责人承担前后端交付，本文给出其多仓工程环境支撑。
