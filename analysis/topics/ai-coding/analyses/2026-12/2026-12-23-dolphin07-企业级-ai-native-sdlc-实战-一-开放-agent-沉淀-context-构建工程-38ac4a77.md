---
schema_version: 1
article_uid: dolphin07:2026-12-23:38ac4a77
account: dolphin07
article_title: 企业级 AI Native SDLC 实战（一）：开放 Agent、沉淀 Context、构建工程交付闭环
published_at: '2026-12-23T19:28:36+08:00'
source_url: https://mp.weixin.qq.com/s/EPG-o6S5qIwSRo1-4nZmPA
article_path: accounts/dolphin07/articles/2026-12/2026-12-23-企业级-ai-native-sdlc-实战-一-开放-agent-沉淀-context-构建工程-38ac4a77.md
topic: ai-coding
topic_title: AI Coding 工程化与度量
analyzed_at: '2026-12-24T10:30:00+08:00'
ingested_at: '2026-12-24T10:10:01+08:00'
analyzer: workbuddy-daily-auto
summary: 用「海水模型」划定企业 AI 研发基础设施的建设边界：通用智能开放复用、Engineering Harness 自主建设、Enterprise Context 持续积累。
key_points:
- 「海水模型」：通用智能像上涨的海水，平台要托起不会因换模型而失效的工程资产（Context、Contract、Evidence）。
- 能力分三类：General Intelligence 开放复用、Engineering Harness 自主建设、Enterprise Context 持续积累。
- Nexum 让 Hub 只管共享资产与交付事实、以 Task Workspace 拆开任务与对话 Session，并保留 Client 与 Plugin 两条平行路径。
- Engineering Harness 的主链路是契约与工作树准备、授权内自主实现、物理隔离的独立验证、基于证据的门禁交付四件事。
- 临时工程补偿针对模型短板，但必须可拆卸、可替换，模型补齐并经评测确认后及时删除。
claims:
- key: c1
  kind: conclusion
  statement: 企业级 Coding Harness 应把能力分三类治理：General Intelligence 开放复用、Engineering Harness 自主建设、Enterprise Context 持续积累，而非自建 Agent Loop 或替 Agent 编排每一步思考。
  evidence: 文中以「海水模型」给出三类能力及其典型内容与容易走偏的做法对照表：General Intelligence 对应自建更弱的通用 Agent Loop，Engineering Harness 对应替 Agent 编排内部每一步思考顺序，Enterprise Context 对应散落在静态文档里、脱离任务与版本。
  confidence: medium
  scope: Nexum 的企业级 AI 研发基础设施设计；作者自举实践
  relation: supports
  targets:
  - C-061
  note: 补充了「海水模型」这一能力三分法及每类的易走偏做法，佐证 C-061 关于企业工程体系与通用智能之间能力缺口的判断。
- key: c2
  kind: viewpoint
  statement: 平台若把核心价值建立在弥补当前模型的短板上，模型一升级平台就会最先过时；针对模型短板的临时工程补偿必须可拆卸、可替换。
  evidence: 文中举例：早期模型易遗漏跨文件改动，平台设计很重的步骤编排强迫 Agent 按固定模板填表；等原生 Agent 能力上来后这套「保姆式编排」既限制强模型又很难从平台拆掉。作者主张补偿必须可拆卸，模型补齐且经评测确认后删掉约束。
  confidence: medium
  scope: 模型以月为单位迭代、企业平台建设以年为周期的场景；作者经验判断
  relation: supports
  targets:
  - C-037
  note: 补充了「平台价值不能建立在弥补模型短板上」的反例，以及临时补偿必须可拆卸的工程约束。
- key: c3
  kind: practice
  statement: Nexum 让 Hub 只管理共享资产与交付事实（签发任务契约与授权上下文、接收产物引用/验证证据/交付回执），并以 Task Workspace 把「任务」与「对话 Session」拆开，使 Session 只是某次交互而 Task 是持续存在的交付单元。
  evidence: 文中第 02 节的三项架构划分：Hub 不把企业已有 Git/需求/CI 全量同步重建，也不镜像研发本机工作树与全量终端日志；Task Workspace 收进 Spec、上下文、多仓独立 Worktree 与阶段产物；并说明个人用 Coding Agent 时窗口关闭或上下文超限现场就断。
  confidence: medium
  scope: Nexum 顶层架构设计；依赖现有 Git/需求系统/CI 保留权威地位
  relation: supports
  targets:
  - C-076
  note: 补充了 Hub 与 Task Workspace 的职责边界及 Session 与 Task 分离的理由。
- key: c4
  kind: practice
  statement: Engineering Harness 的交付主链路应包含四个动作：契约与现场准备、授权边界内自主实现、物理隔离的独立验证、基于证据的门禁交付；独立验证须使用分离的验证工作树且禁止验证 Agent 继承 Coding 阶段对话上下文。
  evidence: '文中列出四步：按仓库拉独立开发 Worktree；Coding Agent 在受控工作树与沙箱权限内自主改码；Testing/Review 针对候选提交拉全新 Detached Verify Worktree，设置 inheritAgentTranscript: false，只读评审后强制检查 git status 零改动，验出问题生成结构化缺陷报告打回；各仓保留独立分支、PR、CI，证据与审批齐备后由统一任务契约收口。'
  confidence: medium
  scope: Nexum 自举工程已跑通单仓与跨仓（平台主仓 + nexum-spec）多条交付，尚无量化对照
  relation: supports
  targets:
  - C-028
  - C-064
  note: 为 Dynamic Harness 与独立验证机制补上 Nexum 的具体工程实现与分离验证工作树细节。
- key: c5
  kind: viewpoint
  statement: 即便模型持续变强，企业 Context（资金对账口径等）与 Contract、Evidence 的价值不降反升，因为它们无法从模型权重中获得，也不能由生成者自证。
  evidence: 文中指出「即便模型再聪明十倍，它依然不知道你们公司上周刚改过的一条资金对账口径，也不能自己批准自己的代码上线」，并称海水越涨 Context、Contract 和 Evidence 价值越高。
  confidence: medium
  scope: 企业级研发场景；作者观点
  relation: supports
  targets:
  - C-026
  note: 补充了「Context/Contract/Evidence 价值随模型变强而升高」的论证，佐证生成者不可自证、需独立证据。
claim_effects:
- key: c1
  relation: supports
  claim_id: null
  targets:
  - C-061
- key: c2
  relation: supports
  claim_id: null
  targets:
  - C-037
- key: c3
  relation: supports
  claim_id: null
  targets:
  - C-076
- key: c4
  relation: supports
  claim_id: null
  targets:
  - C-028
  - C-064
- key: c5
  relation: supports
  claim_id: null
  targets:
  - C-026
open_questions:
- Nexum 自举跑通的多条单仓与跨仓交付，缺少效率、缺陷率等可量化对照数据。
- 「经评测确认后删掉对应约束」的评测标准与阈值未在文中给出。
- Hub、Task Workspace、Detached Verify Worktree 的额外开销与失败模式有待实践数据验证。
---

## 文章速览

- **研究问题 / 背景**：模型与原生 Coding Agent 的迭代周期以月计，企业平台建设周期以年计。作者追问：随着模型越来越强，企业级 Coding Harness 里哪些东西会贬值、应保持可替换，哪些会越来越值钱、值得长期积累。
- **方法与材料**：基于 Nexum 的顶层架构设计文档与「Nexum Build Nexum」自举实践，从设计哲学、系统架构、工程运行三个层面展开；属于作者一手实践经验，非受控实验。

## 核心观点与论证

文章先用反例指出问题：早期模型遗漏跨文件改动、长上下文跑偏，平台于是设计很重的步骤编排，强迫 Agent 按模板填表；但原生 Agent 能力上来后，这套「保姆式编排」既限制强模型又极难拆掉。由此提出「海水模型」——通用智能是持续上涨的海水，平台要承载不会因换模型而失效的工程资产（业务与系统 Context、交付目标 Task、约束与验收 Contract、可核对的 Evidence）。

在这一原则下，作者给出三类能力与对应建设策略、典型内容、易走偏做法；并把模型当前短板上的「临时工程补偿」限定为必须可拆卸、可替换，等模型补齐并经评测确认后删除约束。

## 关键结论、数据与事实

- **能力三分法**：General Intelligence 开放复用（模型推理、任务规划、代码生成、原生工具调用）；Engineering Harness 自主建设（任务契约、持久 Workspace、独立验证与交付门禁）；Enterprise Context 持续积累（业务口径、工程规范、历史架构决策、专项 Skills）。
- **架构分工**：Hub 只管共享资产与交付事实，不重建企业已有 Git/需求/CI，也不镜像本机工作树与全量终端日志；以 Task Workspace 把 Task 与 Session 拆开；Client 与 Plugin / 开放 API / MCP 是两条平行路径。
- **交付主链路四件事**：契约与现场准备 → 授权边界内自主实现 → 物理隔离的独立验证（Detached Verify Worktree、`inheritAgentTranscript: false`、只读评审后检查 `git status` 零改动）→ 基于证据的门禁交付。
- 文中称该主链路已跑通涵盖单仓与跨仓（平台主仓 + 开源协议仓 `nexum-spec`）的多条真实交付，但未给出效率或缺陷率等量化数据。

## 对团队 / 业务的启示

适合作为企业设计 Coding Harness 的边界检查表：先问清哪些能力应由模型开放复用、哪些必须自建、哪些要沉淀为组织资产，再决定哪些步骤编排属于「针对当前短板、可拆卸」的临时补偿。独立验证的分离工作树与上下文隔离是可直接借鉴的工程机制。落地前提是已有 Git/需求/CI 生态保持权威地位；若团队规模小或任务以脚本为主，重型的 Hub 与门禁未必划算。

## 局限、争议与待验证

- 全文为作者自述的架构理念与自举经验，缺少对照组、耗时与缺陷率等可量化指标。
- 「经评测确认后删掉约束」中的评测标准与阈值未说明。
- 分离验证工作树、Hub 的额外运行成本与失败模式有待后续文章与更多团队验证。
- 文末含「AI Native 转型自习室」知识星球引流段落，属作者自有社区推广，不影响正文技术判断，已在采集时评估。

## 关联阅读

- 佐证本专题 [C-061](../claims.yaml)（通用智能与企业工程体系的能力缺口）、[C-037](../claims.yaml)（上下文规则折旧）。
- 支撑 [C-076](../claims.yaml)（Space/Task/Workspace 粒度）、[C-064](../claims.yaml)（Dynamic Harness）、[C-026](../claims.yaml)（验证不可自证）、[C-028](../claims.yaml)（完成门禁）。
- 同系列前作：《企业级 Spec Coding：从个体 AI 提效到组织工程能力》（2026-12-20）、《技术管理：2026 AI Coding 研发范式升级与 2027 AI Native 规划》（2026-12-18）。
