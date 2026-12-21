---
schema_version: 1
article_uid: beautyarch:2026-12-21:a7bb24d1
account: beautyarch
article_title: Anthropic 官方：重新思考 Claude Code 最佳实践
published_at: '2026-12-21T08:00:00+08:00'
source_url: https://mp.weixin.qq.com/s/Rm93ovISrsXPgS2FeXClEQ
article_path: accounts/beautyarch/articles/2026-12/2026-12-21-anthropic-官方-重新思考-claude-code-最佳实践-a7bb24d1.md
topic: agent-engineering
topic_title: Agent 工程化与上下文工程
analyzed_at: '2026-12-21T10:55:00+08:00'
ingested_at: '2026-12-21T10:32:54+08:00'
analyzer: workbuddy-daily-auto
summary: Claude Code 最佳实践转向运行配置：用拒绝规则、沙箱、Hook 与 PR 级 CI/审查承接无人值守改动。
key_points:
- 最佳实践重心从提示词转向运行配置：CLAUDE.md 只留不可从代码推断的信息，硬规则升级为拒绝规则、Hook 或 CI。
- Auto Mode 是分类器例外处理而非全部允许；配置需保留默认并清理可绕过分类器的旧 allow 规则。
- Bash 沙箱不覆盖文件工具、MCP 与 Hook，长会话需云端会话与 Network Secret 隔离凭据。
- 验收测试先行并保护测试目录，Stop Hook 以退出码 2 回传失败，PR 级 CI 与分支保护最终兜底。
- 人工审查按风险分级且不由生成者自评；独立审查会话限制 Nit 数量避免无限修复循环。
claims:
- key: c1
  kind: conclusion
  statement: Claude Code 最佳实践的重心已从提示词转向运行配置：CLAUDE.md 只保留模型无法从代码直接得知的信息与原因，删除“始终使用”等过度指令，把绝对不能违反的规则升级为拒绝规则、Hook 或 CI 检查。
  evidence: '文章 1.1-1.3 节称新模型更擅长理解目标，继续堆叠 IMPORTANT/MUST/NEVER 类指令可能让模型过度扩大规则适用范围，例如 IMPORTANT: always use the auth helper 可能被用到脚本与测试中，应改为说明适用范围与原因的写法；CLAUDE.md 应保留服务依赖旧代码、特殊测试命令、规则背后的业务原因等无法从代码推断的信息；/doctor prompt-audit 会检查 CLAUDE.md 与 Skills 找出过时提示且确认前不改文件，/context 可看指令占用；硬规则应升级为拒绝规则、Hook 或 CI 检查。'
  confidence: high
  scope: Claude Code 2026-12 官方最佳实践中文详解
  relation: duplicate
  targets:
  - C-038
  note: 与已入库的 jiagoux 2026-12-18 解读基于同一 Anthropic 官方博客，核心结论相同；本文补充 /doctor prompt-audit、/context 与示例细节，不构成独立新证据。
- key: c2
  kind: conclusion
  statement: Bash 沙箱只约束命令及其子进程，Claude 的 Read/Edit/Write、本地 MCP Server 与 Hook 仍可能在沙箱外运行；持续数小时的会话应改用云端会话，把执行面放到一次性机器并用 Network Secret 由外层代理注入真实密钥。
  evidence: 文章 2.7-2.12 节说明沙箱可限制命令读取文件、写入目录与访问主机，但不覆盖文件工具、MCP Server 和 Hook；云端会话在独立机器上运行、使用全新仓库副本、默认没有本地 .env 与 SSH 密钥、合上笔记本仍可继续，可通过网络密钥使用 API 而不让 Claude 看到密钥本身，默认只开放有限网络访问。
  confidence: high
  scope: Claude Code Bash 沙箱与云端会话（2026-12 官方文档）
  relation: duplicate
  targets:
  - C-068
  note: 与 C-068 引自同一份 Anthropic 官方材料；本文补充了 sandbox 配置字段与云端环境示例，无新的独立证据。
- key: c3
  kind: practice
  statement: Auto Mode 不是“全部允许”且不依赖仓库内配置：其配置只从个人设置、企业托管、--settings 或 SDK 读取，应按 environment/allow/soft_deny/hard_deny 声明信任边界并保留 $defaults，清理可能绕过分类器的旧 allow 规则，并用 /auto-mode-setup 与 claude auto-mode critique 检查歧义。
  evidence: 文章 2.1-2.5 节称 Auto Mode 通过独立分类器审查操作，连续三次或累计二十次被阻止后会请求人工批准；它忽略 Bash(*) 等过宽规则，但具体规则 Bash(git push *) 仍可能匹配 git push --force 而绕过分类器；可在 ~/.claude/settings.json 用 autoMode.environment/allow/soft_deny/hard_deny 四类配置描述环境、允许、软拒绝与硬拒绝，保留 "$defaults" 才能继续使用默认规则；/auto-mode-setup 可生成配置，claude auto-mode critique 检查歧义或重复；不要将 permissions.ask 中 Bash(git push *) 提交到仓库，否则云端会话可能因等待人工批准而停住。
  confidence: medium
  scope: Claude Code Auto Mode 配置（2026-12 官方实践）
  relation: new
  targets: []
  note: ''
- key: c4
  kind: practice
  statement: 完成标准必须由不可跳过的机制强制执行：改代码前先写并提交验收测试，把测试目录加入拒绝规则避免 Agent 修改测试制造“全绿”；verify Skill 真正启动应用走用户流程但只是指令；Stop Hook 以退出码 2 把失败回传让 Claude 继续修复（0 才能停止），最终每个 PR 由同一 scripts/check.sh 在 CI 复验，并以 CODEOWNERS 与分支保护保护测试和检查文件。
  evidence: 文章 3.1-3.6 节给出做法：先让 Claude 写验收测试并确认后提交，再将 Edit(/tests/acceptance/**) 加入拒绝规则；verify Skill 包含安装依赖、启动应用、准备数据、走流程、尝试失败操作并展示输出或截图；Hook 退出码 0 表示通过可停止，2 表示检查失败并读取 stderr 返回修复，1 或其他值会被判为 Hook 自身出错；Stop Hook 可用 bash 调用 on-stop.sh；CI 在每个 PR 运行 scripts/check.sh，CODEOWNERS 保护决定检查是否通过的文件，默认分支要求 PR、指定 CI Job、Code Owner 审查、新提交撤销旧批准并对管理员生效。
  confidence: high
  scope: Claude Code Hooks/CI/分支保护（2026-12 官方实践）
  relation: new
  targets: []
  note: ''
- key: c5
  kind: practice
  statement: 人工审查投入应与修改风险匹配且风险等级不能由生成代码的 Agent 自行判断：文档/文案等小改自动审查通过后可免人工，普通产品修改 1 人，高风险修改 2 人；可用最近 10 个已合并 PR 找高风险目录并加入 CODEOWNERS，由未参与编写、上下文全新的独立 Claude 会话先审查 PR，并限制 Nit 数量避免风格问题引发无限修复循环。
  evidence: 文章 3.7-3.9 节称独立审查会话没有参与代码编写、拥有全新上下文，不易被原实现思路带偏；REVIEW.md 要求报告文件和代码行作为证据、跳过锁文件/生成代码/CI 已检查内容、风格命名 Nit 最多五个，否则审查器不断提出风格问题会让 Claude 反复修复提交形成无价值循环；修改类型对应人工审查人数：文档文案等小修改自动审查与安全检查通过后可不审查，普通产品修改 1 人，高风险修改 2 人，且不要让代码作者自己判断风险等级，可查看最近十个已合并 PR 找出涉及高风险目录、数据权限、部署配置和认证逻辑的修改。
  confidence: medium
  scope: Claude Code/Code Review 与人工审查流程（作者归纳的官方实践）
  relation: new
  targets: []
  note: ''
- key: c6
  kind: practice
  statement: 验证机制就位后，可用主会话作为编排者接收整体目标、拆分任务、为不同任务启动子会话，并检查回报是否附测试输出、继续跟进 PR；但每个线程都是完整会话并消耗用量，“最多三个线程”只是提示词要求而非系统硬限制，云端 Project 线程不继承仓库拒绝规则与 Hook。
  evidence: 文章 4.1-4.4 节描述 Claude Code Projects 中主会话作为协调者接收目标、拆任务、启动子会话并跟踪结果与后续 PR；配置继承表对比本机、单仓库云端会话与云端 Project 线程，显示根目录 CLAUDE.md、自动模式、仓库拒绝规则与 Hook、Skills、PR CI 的继承差异，其中云端 Project 线程不加载仓库拒绝规则与 Hook；线程数量上限只是提示词要求，每个线程消耗相应用量，主会话与线程可用不同模型，拒绝规则和 Hook 在本机运行线程才确保生效。
  confidence: medium
  scope: Claude Code Projects 多会话编排（2026-12 官方文档）
  relation: new
  targets: []
  note: 其中“云端 Project 线程不加载仓库 deny/Hook”与 C-069 结论一致，此处聚焦主会话编排、上下文继承与用量边界，不重复其结论。
claim_effects:
- key: c1
  relation: duplicate
  claim_id: null
  targets:
  - C-038
- key: c2
  relation: duplicate
  claim_id: null
  targets:
  - C-068
- key: c3
  relation: new
  claim_id: C-075
  targets: []
- key: c4
  relation: new
  claim_id: C-076
  targets: []
- key: c5
  relation: new
  claim_id: C-077
  targets: []
- key: c6
  relation: new
  claim_id: C-078
  targets: []
open_questions:
- Stop Hook 与云端 CI 的检查脚本在真实仓库中如何控制耗时，哪些检查应留给 PR 级 CI？
- 多会话编排中线程数量、权限继承与成本上限的边界，是否会在后续 Claude Code 版本中变化？
---

## 文章速览

- **研究问题 / 背景**：文章解读 Anthropic 官方《重新思考 Claude Code 最佳实践》。随着模型能理解意图并连续工作数小时，Claude Code 的使用重点从“怎么写提示词”转向“怎么配置运行环境”，核心问题变成后台长时间运行时如何保证过程安全、始终围绕目标工作、并验证最终代码质量。
- **方法与材料**：文章按官方 11 条实践展开，拆成引导、批准、检查、编排四部分，包含具体 CLAUDE.md 示例、Auto Mode 配置、拒绝规则与沙箱设置、Stop Hook 退出码和脚本、CI/CODEOWNERS 配置、审查与会话编排提示词。文中插有 AITutor 学习平台与个人微信的推广内容及二维码，属于作者推广区，不改变技术论证。

## 核心观点与论证

作者的框架是：过去由开发者亲自完成的**引导、批准、拒绝、检查和会话启动**，现在分别交给三种机制——模型负责理解目标与普通决策，Harness（权限、Hook 等）约束执行过程，运行环境（沙箱、云端机器、网络规则）限制访问范围。开发者并未退出流程，而是从逐步操作转为设计规则、配置环境和检查结果。

- **引导**：新模型更擅长理解目标，过度的全大写指令可能扩大规则适用范围；CLAUDE.md 应只保留模型无法从代码推断的信息与原因，硬规则改为确定性机制。
- **批准**：Auto Mode 用独立分类器把人工批准变为例外处理，但它仍依赖模型，不是绝对保证；需要用拒绝规则、操作系统级沙箱、云端隔离与 CI/分支保护分层兜底。
- **检查**：安全解决“会不会造成损害”，还需解决“有没有完成正确的事情”；先写验收测试并在修改前提交、保护测试目录、用 verify Skill 真正运行应用、用 Stop Hook 强制失败回传、用 PR 级 CI 独立复验。
- **编排**：当验证基础设施就位后，主会话可以作为协调者拆分任务并调度多个子会话，但每个线程是独立完整会话、消耗用量，且云端线程的权限继承边界需要由项目指令和 CI 补足。

## 关键结论、数据与事实

- **治理从文字迁移到结构**：CLAUDE.md 只放不可从代码推断的信息，删除过度强调指令，硬规则升级为拒绝规则、Hook 或 CI；可用 /doctor prompt-audit 检查过时指令，/context 查看上下文占用（对应 c1）。
- **沙箱与云端的边界**：Bash 沙箱只约束命令及其子进程，内置文件工具、本地 MCP 与 Hook 在沙箱外；云端会话在一次性机器上运行、默认无本地 .env/SSH 密钥，真实密钥以 Network Secret 由外层代理注入（对应 c2）。
- **Auto Mode 配置**：连续三次或累计二十次被阻止后请求人工；忽略 Bash(*) 等过宽规则，但具体 allow 规则可匹配危险命令而绕过分类器；autoMode 只从个人、企业托管、--settings 或 SDK 读取，四类配置需保留 $defaults（对应 c3）。
- **检查强制化**：Stop Hook 退出码 0 通过、2 失败回传、1 或其他被视为 Hook 自身出错；测试目录与检查脚本通过拒绝规则、CODEOWNERS 和分支保护保护；CI 对每个 PR 运行同一 check.sh（对应 c4）。
- **人工审查与独立审查**：文档文案等小改可免审、普通修改 1 人、高风险 2 人，风险等级不能由代码作者自定；独立 Claude 会话审查 PR、Nit 最多五条，避免修复循环（对应 c5）。
- **多会话编排**：主会话作为协调者拆任务、启动子会话并检查回报是否附测试输出；线程上限是提示词要求，云端 Project 线程不继承仓库拒绝规则与 Hook（对应 c6）。

## 对团队 / 业务的启示

1. **把“写规矩”改成“配机制”**：能在执行层确定性拦截的规则（不可逆操作、读取密钥、合并/发布/部署）不要只写在 CLAUDE.md 里；CLAUDE.md 聚焦模型猜不到的业务原因与特殊环境信息。
2. **先保护测试与检查，再谈自动完成**：让 Agent 先写验收测试并提交，随后拒绝其修改测试目录与检查脚本；Stop Hook 和 CI 使用同一检查入口，避免“自测全绿”与测试被改写的风险。
3. **按风险分级分配人工注意力**：低风险文档改动可依赖自动审查与 CI，高风险路径必须强制人工审批；风险等级由流程与历史 PR 数据判定，而非交给生成者自评。
4. **多会话不是免费并行**：线程是完整会话、各自消耗用量，且云端线程不继承本地规则；启用前先准备好项目指令、CI 与成本上限，先从边界清晰的小任务验证。

## 局限、争议与待验证

- 本文是对 Anthropic 官方博客的中文详解，核心结论与已入库的 jiagoux 2026-12-18 解读来自同一来源；文中操作细节（配置字段、提示词、命令）是否随 Claude Code 版本变化需按官方文档核对。
- 文中提到原生 Windows 没有 Bash 沙箱、服务端回退/云端能力取决于套餐与部署方式，不同团队落地路径不同。
- Auto Mode 与沙箱仍依赖模型或存在未覆盖路径（文件工具、MCP、Hook 在沙箱外），不能作为绝对安全边界；云端环境安装脚本失败时部分入口仍可能继续启动，需人工检查输出。
- 文章含 AITutor 平台与个人微信推广，引用其内容时需注意作者的推广动机；但技术主体来自官方公开文档。

## 关联阅读

- 本专题 C-038（治理从文字迁移到系统结构）、C-039（提示词减法边界）、C-067（Auto Mode 与人工审批对照实验）、C-068（沙箱与云端会话隔离）、C-069（云端多会话与 PR 门禁）。
- jiagoux 2026-12-18《Claude Code 官方重新思考最佳实践：模型变强了，开发方式也该变了》分析与对应原文。
- Claude Code 官方博客《Rethinking Claude Code best practices》（2026-12-16）及 Hooks、沙箱、云端会话文档。
