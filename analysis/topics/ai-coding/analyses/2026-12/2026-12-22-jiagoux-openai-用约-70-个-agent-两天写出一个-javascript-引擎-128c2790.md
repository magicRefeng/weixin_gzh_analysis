---
schema_version: 1
article_uid: jiagoux:2026-12-22:128c2790
account: jiagoux
article_title: OpenAI 用约 70 个 Agent，两天写出一个 JavaScript 引擎
published_at: '2026-12-22T22:16:13+08:00'
source_url: https://mp.weixin.qq.com/s/8aPYCB-p5az5ort5M8PWiA
article_path: accounts/jiagoux/articles/2026-12/2026-12-22-openai-用约-70-个-agent-两天写出一个-javascript-引擎-128c2790.md
topic: ai-coding
topic_title: AI Coding 工程化与度量
analyzed_at: '2026-12-23T10:42:00+08:00'
ingested_at: '2026-12-23T10:25:28+08:00'
analyzer: workbuddy-daily-auto
summary: OpenAI jillclimb 用 1 人带约 70 个 Agent 两天写出 37 万行 Rust 引擎，但 100% 一致性通过仍漏掉平方复杂度问题。
key_points:
- OpenAI 为 Code Mode 脚本自研可快照 JS 引擎 jillclimb：现有基础设施中 1 个 JS 程序在执行就有约 100 个在等待，V8 快照只解决冷启动。
- 1 位工程师带约 70 个 GPT-Ada Agent，前 48 小时产出约 33.5 万行 Rust 代码与测试，最终 377,512 行、2,021 次提交；前期准备只写 889 行代码却占首版前人类输入词数的 61.5%。
- 人类的主要动作是定硬约束（禁 unsafe、no_std、无外部依赖）、外接一致性测试套件与成熟引擎 Oracle 对拍、拆小模块、专派清理 Agent。
- 运行时快照只能在归还独占租约后的安全点落盘：挂起在宿主异步调用中的状态无法序列化，快照返回 Busy；未安全提交的环境直接报废。
- 99,162 个必测模式 100% 通过，但社区实测 40,000 键对象 Object.keys 耗时 20.9 秒、for-in 40.7 秒，规范测试查不出复杂度退化。
claims:
- key: c1
  kind: data
  statement: OpenAI 的 jillclimb 项目由 1 位工程师带领约 70 个 GPT-Ada Agent 完成：前 48 小时产出约 33.5 万行 Rust 代码与测试，最终全仓 377,512 行、2,021 次提交。
  evidence: 文章综合 OpenAI 官方发布与 97 站交互式开发记录：前期准备 889 行代码、主构建期 1,936 次提交新增 33.4 万行 Rust、首版累计约 33.5 万行；后续兼容性阶段新增 42,042 行（占最终总量 11.1%），全仓 377,512 行、2,021 次提交；主构建期约 70 个 Agent 累计 3,276 工时（平均约 270 CPU、超 1 TiB 内存）。
  confidence: high
  scope: OpenAI jillclimb 项目（2026-12-21 开源），官方开发记录统计口径
  relation: new
  targets: []
  note: ''
- key: c2
  kind: practice
  statement: 大规模多 Agent 写代码的可控性主要取决于人类在前期把硬约束与验收基准定死，而不是逐行编码：jillclimb 前期只写 889 行代码却投入了首版前 61.5% 的人类输入词数。
  evidence: 开发记录显示前期准备阶段代码仅 889 行、工程师输入 1,310 词（占首版完工前人类输入总词数 61.5%），前 48 小时主构建期只输入 820 词；约束包括禁止 unsafe、解释器库 no_std 仅依赖 core 与自家 crate、不引入外部依赖、宿主托管存储与时钟/随机数/IO、链接脚本检查无 panic handler、拉全集 Clippy 规则；另要求接入 5–10 套一致性测试套件、拆成极小单模块库、专派一批 Agent 只做抽公共抽象与清理重复（cleaning slop），并在第 60 站撤掉跨版本迁移系统专注单版本快照。
  confidence: medium
  scope: OpenAI jillclimb 单一项目案例（官方开发记录为第一人称叙述，不同模型与任务条件不可简单归因）
  relation: new
  targets: []
  note: ''
- key: c3
  kind: conclusion
  statement: 规范一致性测试全部通过并不能证明 AI 生成的实现可用：jillclimb 第 97 站 99,162 个必测模式 100% 通过，但开源首日社区实测 40,000 键对象 Object.keys 耗时 20.9 秒（Object.values 0.36 秒）、for-in 40.7 秒，呈平方复杂度。
  evidence: '第 97 站计分 99,162 个必测模式 100%（口径排除 4 个原始未通过项），非必测分类 staging 2,779/2,791、other 861/1,462；GitHub Issue #12 在提交 0ebfe1c 命令行实测 40,000 属性对象：仅构建 0.24 秒、Object.values 0.36 秒、Object.keys 20.9 秒、JSON.stringify 20.6 秒、for-in 40.7 秒，属性 20,000→40,000 时 Object.keys 从 5.2 秒涨到 20.9 秒；根因同一 heap/lib.rs 已有 O(n log n) 的 snapshot_keys 快路径但三处走逐键重扫慢路径。文章注明社区性能报告未在本地独立复现。'
  confidence: medium
  scope: jillclimb 提交 0ebfe1c 的社区实测（未本地复现）；规范一致性测试面向小输入语义，不覆盖复杂度与极端边界
  relation: new
  targets: []
  note: ''
- key: c4
  kind: practice
  statement: 独立验收闸门应由外部规范套件、成熟引擎 Oracle 对拍与禁止修改测试组成：与规范冲突一律算自己的 bug、必须修语义，例外需保留原始失败计数与理由。
  evidence: 第 3 站要求把其他成熟 JS 引擎做成预构建基准放进测试环境，规范模棱两可时让 Agent 写小程序与其他引擎对拍；第 90–93 站立规矩：凡与规范套件冲突一律算自己的 bug、必须修语义、不许动测试，只有两套外部规范互相打架才交人拍板，且每条例外保留原始失败计数并写明理由；第 95 站 32 个通过配置中仍有 5 个保留 55 条经审核的原始未通过项。
  confidence: high
  scope: jillclimb 项目的 AI 产出验收流程（官方开发记录）
  relation: supports
  targets:
  - C-015
  note: 补充了 AI 批量写代码场景下的独立闸门样本：闸门由外部规范套件与 Oracle 决定，且不允许被检查的 Agent 修改测试。
- key: c5
  kind: conclusion
  statement: 长程 Agent 脚本的运行状态只能在归还独占租约后的安全点保存快照：挂起在宿主异步调用中的状态无法序列化，快照返回 Busy；中途取消或未安全提交的环境会被直接标废、拒绝再执行。
  evidence: 源码静态核对：每环境一把 WriteLease，工作线程退出但挂起的 Rust Future 仍持租约且状态在宿主 Future 状态机中，线程测试调用 realm.snapshot 返回 Busy 且不写输出；未安全提交的取消/Drop 会让引擎收回钥匙时把环境标为报废，后续执行返回 InvalidState；12 月 9 日补 wait_snapshot 排队等安全点，同一环境只能挂一个等待请求、且唤醒不等于独占下一次执行；另一条 activation_snapshot 用例因外层脚本结束已归还租约而成功落盘。
  confidence: high
  scope: jillclimb 提交 0ebfe1c 的 Rust 运行时与测试（源码静态核对，未本地编译运行完整引擎）
  relation: new
  targets: []
  note: ''
- key: c6
  kind: conclusion
  statement: 执行现场快照无法判断外部副作用是否已发生：同一份快照可能对应请求尚未发出或远端已建单，可恢复 Agent 必须由宿主依赖幂等键、持久任务编号或人工核对来避免重复提交。
  evidence: 文章以建三张工单为例指出『请求没发出去』和『工单已建好、回包丢在半路』在 JS 快照里完全相同；据此列出下游三种能力：支持幂等键时把请求号随快照绑定并落盘、支持持久任务编号时先提交再轮询、只支持普通查询时重启后查不到不能认定未创建，应停下交人核对；建议测试专门造『第三张工单刚落库、响应回传中杀进程』的故障点再核对单数。
  confidence: high
  scope: 带外部有副作用调用且可中断恢复的 Agent 脚本；结论为设计推理与源码行为结合，非线上故障统计
  relation: new
  targets: []
  note: ''
- key: c7
  kind: data
  statement: OpenAI 披露其基础设施中每有 1 个 JS 程序在执行，就有约 100 个在等待，这是其为 Code Mode 脚本自研可快照运行时的直接动因。
  evidence: 文章引 OpenAI 发布文：此前让模型查几十份构建日志再批量建工单会把上下文撑爆，改为模型写 JS 串工具调用的 Code Mode（自 GPT-5.6 起为默认方式）；OpenAI 披露每 1 个 JS 程序执行对应约 100 个等待（等接口、编译、外部工具），而 V8 自定义启动快照解决的是冷启动公共库预加载，不是单任务中途续跑，且 V8 即使关 JIT 仍能被红队挖出漏洞，隔离成本重。
  confidence: medium
  scope: OpenAI 自有基础设施（发布文披露，未给出统计口径；官方未声称这 100 个等待任务都能直接快照）
  relation: new
  targets: []
  note: ''
claim_effects:
- key: c1
  relation: new
  claim_id: C-088
  targets: []
- key: c2
  relation: new
  claim_id: C-089
  targets: []
- key: c3
  relation: new
  claim_id: C-090
  targets: []
- key: c4
  relation: supports
  claim_id: null
  targets:
  - C-015
- key: c5
  relation: new
  claim_id: C-091
  targets: []
- key: c6
  relation: new
  claim_id: C-092
  targets: []
- key: c7
  relation: new
  claim_id: C-093
  targets: []
open_questions:
- 单项目 1 人 + 70 Agent 的模式能否迁移到私有代码库与非 Rust 运行时，缺少对照实验。
- 外部副作用（如建单）的去重责任划线在宿主后，长期幂等与对账是否需要运行时协议支持。
- 37 万行 AI 代码在 npm 生态兼容性与性能上还需多少人工投入，尚无公开数据。
---

## 文章速览

- **研究问题 / 背景**：OpenAI 在 Code Mode（模型写 JavaScript 串起多个工具调用、只回摘要）成为默认方式后，遇到两类硬约束：大量脚本长时间等待（1 个在执行、约 100 个在等待），而 V8 的快照只解决冷启动、不管单任务中途续跑；同时模型写的 JS 必须按不可信代码隔离，V8 关掉 JIT 后仍能被红队打出实质漏洞，只能层层叠沙箱、虚拟机与网络隔离。文章追问：为什么不直接用 V8、1 人怎么带 70 个 Agent、暂停为什么有时不能存快照、37 万行 AI 代码凭什么验收。
- **方法与材料**：拆解 OpenAI 2026-12-21 开源的 Rust 版 JS 引擎 jillclimb（提交 `0ebfe1c`）的源码与测试、97 站交互式开发记录与三阶段统计、Hacker News 上作者 `anp` 的回复、GitHub 首日 17 个 Issue 的社区实测，并结合 Anthropic Messages API 迁 Rust、Anthropic Rattle 两个对照案例。文章注明源码为静态核对、未本地编译完整引擎，社区性能报告未独立复现，JS 异步示例在 Node.js 下实跑核对。

## 核心观点与论证

1. **为什么重造引擎**：V8 快照是启动前预加载公共库的冷启动优化，不知道每个任务跑到一半的私有进度；而任务中断时最危险的不是重写代码，而是外部副作用已经发生却没回执（第三张工单可能已建好）。此外隔离不可信代码的成本太重。若能造一个可嵌入宿主进程、又能保存运行状态的干净解释器，外围沙箱可削掉一大半。
2. **1 人如何带 70 个 Agent**：作者的观察是工程师几乎不写业务代码，把精力放在四件事——先定编码红线（禁 `unsafe`、`no_std`、无外部依赖、宿主托管外界能力、Clippy 全集）、用外部测试验收（一致性套件 + 其他引擎 Oracle 对拍）、拆极小模块并专派 Agent 清理重复（cleaning slop）、以及砍掉跨版本迁移这类过早复杂化（第 60 站撤回自动迁移系统）。前期准备只写 889 行代码却用了首版前 61.5% 的人类输入词数，主构建 48 小时只说了 820 词。
3. **暂停不等于能存快照**：引擎给每个环境一把 `WriteLease`，挂起在宿主异步函数里的任务虽然工作线程退出，但租约仍由挂起的 Rust Future 持有、状态在其状态机中，编码器序列化不了，`snapshot` 直接返回 `Busy`。只有外层脚本结束、钥匙归还，且没有未完成外部原子等待或异步资源释放时，才能落盘；中途取消或 Drop 的环境一律报废（`InvalidState`）。后续补的 `wait_snapshot` 只是排队到安全点。
4. **快照还原要守微任务顺序**：`first`/`second` 共用同一 Promise 的用例恢复后结果是 `ab74` 而非 `a7b4`，说明 `.then` 回调要重新排到微任务队尾；测试用 `replay_steps` 每步拍快照、恢复副本、逐字节比对，并把调用帧数与挂起表条目数一致性作为编码前校验。
5. **外部副作用归宿主**：快照只能保存内存现场，远端是否已建单必须由宿主按下游能力处理（幂等键 / 持久任务号 / 人工核对）。文章把 jillclimb 与 OpenCode Psychoscript 对比：后者把 `idempotent`、`durable` 协议包进运行时，前者把内核削得更薄、把不确定性留给宿主。
6. **37 万行怎么验收**：项目方靠外部规范套件、Oracle 对拍、禁 `unsafe` 与链接期无 panic 检查建立外围防线，必测模式全通过；但社区首日发现 `Object.keys`、`JSON.stringify`、`for-in` 的平方复杂度退化与字符串 `+=`、超大字符串等边界问题，说明“全绿”只覆盖小输入语义。

## 关键结论、数据与事实

- **规模数据（官方记录）**：1 位工程师 + 约 70 个 GPT-Ada Agent；前 48 小时 1,936 次提交、新增 33.4 万行 Rust、首版约 33.5 万行；主构建期 3,276 Agent 工时，平均约 270 CPU、超 1 TiB 内存；第 40 站一致性通过率 98.354%；最终 377,512 行、2,021 次提交；后续兼容性阶段新增 42,042 行（11.1%）却耗 2,027 词与 1,652 工时（全程 4,928 工时的三分之一）。
- **验收口径**：第 95 站 32 个测试配置全部通过，但其中 5 个仍保留共 55 条经审核的原始未通过项；第 97 站 99,162 个必测模式 100%（排除 4 个原始未通过项），非必测 `staging` 2,779/2,791、`other` 861/1,462。
- **社区反例（Issue #12）**：40,000 属性对象，构建 0.24 秒、`Object.values` 0.36 秒、`Object.entries` 0.36 秒，`Object.keys` 20.9 秒、`JSON.stringify` 20.6 秒、`for-in` 40.7 秒；键数 20,000→40,000 时 `Object.keys` 5.2 秒→20.9 秒。提交者称 Node.js 进程内约 10 毫秒，但测量方式不同不直接换算。根因是同一文件已有 `O(n log n)` 快路径而三处走了逐键重扫慢路径（文章注明没有公开证据证明由 Agent 分工造成）。
- **运行时语义**：挂起 Future 持租约 → `snapshot` 返回 `Busy`；`wait_snapshot` 同一环境只能挂一个、自己不推进 JS、唤醒不等于拿到执行机会；燃料在内核层耗尽改为异步让出、快照保存与恢复不计燃料，超限策略由宿主决定。
- **对照案例**：Anthropic Messages API 迁 Rust，AI 版过约 98% 测试但生产流量比对只有约四分之一一致（旧测试与原实现耦合、100 多处断言被改松），最终靠线上影子流量回放与逐字节差异兜底；Anthropic Rattle 走形式化验证与编译器强制合同。

## 对团队 / 业务的启示

- **把预算前移**：大规模让 Agent 写代码时，人类最值钱的投入是开局定红线与验收基准（禁什么、依赖什么、用什么外部套件裁决），而不是中途盯代码。落地前提是团队已有可自动运行的外部验收资产；没有独立验收基准时，这套做法会退化成“AI 自证”。
- **验收要看覆盖维度而不是通过率**：一致性测试覆盖小输入语义，覆盖不了复杂度、性能与极端边界。可借鉴的做法是给关键实现加独立的性能/复杂度基准，把社区或第三方复现纳入验收；不要用“全绿”替代风险判断。
- **长任务状态恢复要先划清边界**：若团队自建 Agent 脚本运行时或使用可中断工作流，先区分“可以跨线程继续”和“可以落盘恢复”，再检查外部副作用的下游是否支持幂等键或持久任务号；对只支持查询的下游，宁可停下交人核对。
- **不适用场景**：多数团队脚本秒级跑完，为它们自建可快照运行时并不划算；本文的四道边界问题表更适合用来对照自查，而不是照搬架构。

## 局限、争议与待验证

- 开发记录是项目方第一人称叙述，模型与任务条件不同，不能把“1 人 + 70 Agent”直接归因成通用生产率；作者自己也在 Hacker News 承认“37 万行、100% 通过”这类指标分量不足，并指出剩余边缘兼容性可能要长期投入。
- 社区性能与边界问题在命令行 `--bounded` 模式下测得，与默认引擎行为不同；文章未本地复现，跨引擎倍数也不可直接换算。
- 快照设计把外部副作用去重留给宿主，文章未给出托管元数据契约的完整规范，长期是否会演进成运行时协议仍待观察。
- `Object.keys` 等慢路径是否与多 Agent 分工有关没有公开证据，仅为作者的联想。

## 关联阅读

- 同一专题中关于独立验证闸门的结论 C-015、C-026、C-066、C-067，以及 C-069（增加同质 Worker 不能提升可靠性，需要分工、独立审查与落盘外部记忆）。
- 同一专题 C-034（Guidance / Constraint / Gate 三类治理机制）可对照本文“前期硬约束 + 外部规范套件 + 不改测试”的组合。
- 架构师 2026-12-13《Google 的 1,300 次实验：AI 自测全绿，真就能放心交付吗》提供了另一组“全绿但不可交付”的量化证据（C-066~C-070）。
