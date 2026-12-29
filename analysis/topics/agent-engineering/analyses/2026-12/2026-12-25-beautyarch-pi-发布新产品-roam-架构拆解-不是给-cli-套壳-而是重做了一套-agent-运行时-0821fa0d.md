---
schema_version: 1
article_uid: beautyarch:2026-12-25:0821fa0d
account: beautyarch
article_title: Pi 发布新产品 Roam 架构拆解：不是给 CLI 套壳，而是重做了一套 Agent 运行时
published_at: '2026-12-25T08:00:00+08:00'
source_url: https://mp.weixin.qq.com/s?__biz=MzIzODIzNzE0NQ%3D%3D&idx=1&mid=2654459780&sn=538b96a91010c0342b286b319cdb6400
article_path: accounts/beautyarch/articles/2026-12/2026-12-25-pi-发布新产品-roam-架构拆解-不是给-cli-套壳-而是重做了一套-agent-运行时-0821fa0d.md
topic: agent-engineering
topic_title: Agent 工程化与上下文工程
analyzed_at: '2026-12-29T11:05:00+08:00'
ingested_at: '2026-12-29T10:14:40+08:00'
analyzer: WorkBuddy 自动任务
summary: Pi Roam 是面向多人、多会话、多应用、长期在线的 Agent 运行时：Chord 管对象与同步，Durable 管任务恢复，Place/Thing/Tick 管权限，Code Mode 按需加载工具。
key_points:
- Pi Roam 与 Pi CLI 共享模型层与 Code Mode，但 Agent 主循环和应用运行时是两套实现，不是网页套壳。
- Server 统一入口与权限仲裁、每会话一个 Worker；Worker 按需拉起、空闲约 5 分钟回收、崩溃按退避恢复。
- Chord 用 Contract/Facet/Reference 统一跨进程对象，Principal 由链路握手确定，权限检查在对象路由与方法层。
- Pi Durable 以 Task/Phase/Checkpoint 实现阶段边界恢复，requestId 去重；外部副作用仍需幂等键或分阶段提交。
- Code Mode 不把所有工具 Schema 塞进提示词；QuickJS 沙箱只隔离编排脚本，不隔离 bash 与文件系统。
claims:
- key: c1
  kind: fact
  statement: Pi Roam 与 Pi CLI 共享模型接入、Code Mode、Schema、MCP 等基础包，但 Agent 主循环与应用运行时是两套实现：Pi CLI 用 pi-agent-core + pi-tui，Pi Roam 用 pi-durable + Chord/React，apps/roam 不依赖 pi-coding-agent 或 pi-agent-core。
  evidence: 第 01 节对比 package.json 依赖：Agent 主循环 Pi CLI 用 @earendil-works/pi-agent-core、Pi Roam 用 @earendil-works/pi-durable；应用与界面运行时分别为 pi-tui 与 @earendil-works/chord + React；扩展单位分别为 Extension/Skill/Package 与 Plugin（Server/Worker/Web 三个 Facet）；并明确 apps/roam 没有依赖 pi-coding-agent 或 pi-agent-core。官方称 Pi Roam 目前不取代 Pi CLI，两者还不能一一映射。
  confidence: high
  scope: Pi Roam Public Alpha（2026-12-21 开源，核对提交 a6f957f、版本 1.11.0）与 Pi CLI 的架构对比
  relation: new
  targets: []
  note: ''
- key: c2
  kind: practice
  statement: Pi Roam 采用“One Pi per person”与每会话一个 Worker 的进程拓扑：Server 是统一入口与权限仲裁点，Worker 按需拉起、空闲约 5 分钟回收、启动 60 秒未就绪会被杀掉、崩溃后按 1 秒起步翻倍递增最高 10 分钟的退避恢复。
  evidence: 第 02 节：每个 Pi Roam 安装有自己的服务端进程、配置目录、数据目录和所有者；页面通过 /chord WebSocket 连到 Server，Server 先查 SessionAccess 做路由准入再建立到 Worker 的 IPC 路由；一个 Worker 对应一个 Session（含主 Agent 与 Subagent）；pi.runner 在会话首次使用时 Fork Worker，空闲约 5 分钟且无未完成引用/调用/Job 时关闭，启动 60 秒未就绪被杀掉，崩溃或链路丢失后按 1 秒起步、翻倍递增、最高 10 分钟退避恢复。
  confidence: high
  scope: Pi Roam 源码与官方文档描述（版本 1.11.0）
  relation: supports
  targets:
  - C-031
  note: 补充了 Pi Roam 以 Server+每会话 Worker 拓扑实现按需拉起、空闲回收与故障恢复的工程细节，支持 C-031“Agent Runtime 核心是任务生命周期管理”的判断。
- key: c3
  kind: conclusion
  statement: Chord 把跨进程应用统一为 Contract、Facet 与 Reference：调用方拿到的是可订阅、可远程调用的引用而非对象本体；每条 Link 在握手时确定 Principal，后续调用继承链路身份，权限准入发生在对象路由与方法层而不是前端隐藏按钮。
  evidence: 第 03 节：Chord 对象先声明带版本 Contract（类型名、version、params、members JSON Schema、所在 Host），插件为某类 Host 写的声明叫 Facet；调用方拿到 Reference，状态可 Watch 订阅，方法调用为远程或本地调用；每条 Link 在握手时确定 Principal，客户端在参数里塞身份字段不算数；浏览器页面以具体的人为 Principal，访客调用经服务端转发时不会自动升级成服务端权限；准入检查发生在对象路由和方法层，而不是只画在 UI 上。
  confidence: high
  scope: Pi Roam 的 Chord 运行时与权限模型（源码核对）
  relation: new
  targets: []
  note: ''
- key: c4
  kind: practice
  statement: Pi Durable 把模型请求、工具调用与后台工作抽象为 Task，按 Phase 提交 Checkpoint；恢复发生在阶段边界，未完成的 Phase 会从头重跑，因此副作用需拆到清晰的 Phase 边界或做幂等，requestId 用于去重，外部有副作用操作仍需业务方幂等键或分阶段提交。
  evidence: 第 04 节：Durable 把模型请求、工具调用、用户自定义后台工作抽象成 Task，任务按 Phase 推进，每个 Phase 结束时通过 runtime.commit() 写入新状态或 Checkpoint；官方文档说明 Phase 内没有“存一半”的魔法，进程重启后未完成 Phase 从头执行，副作用要拆到清晰边界或在 Phase 内幂等；提交用户消息支持 requestId，超时重发同一 requestId 返回原 Submission；支付、发邮件、写第三方工单等外部副作用仍需业务方提供幂等键或分阶段提交。
  confidence: high
  scope: Pi Durable 的任务恢复语义（源码与官方文档）
  relation: supports
  targets:
  - C-106
  note: 补充了阶段边界恢复、Phase 从头重跑与 requestId 去重的具体实现，与 C-106“Durable Workflow 加幂等性”一致。
- key: c5
  kind: practice
  statement: Pi Roam 默认在 Code Mode 下不把所有工具 JSON Schema 放进 System Prompt：工具按命名空间按需查询，模型写 JavaScript 脚本编排调用，嵌套工具输出不进入上下文；QuickJS 沙箱（默认 64 MiB 堆、timeout 与输出 Token 预算）只隔离编排脚本，不隔离脚本调用的 bash 与文件系统。
  evidence: 第 05 节：大部分工具收进各自命名空间，提示词只放一行命名空间说明；模型先通过 api("命名空间") 查询说明、工具列表与参数结构，再写 JavaScript 脚本调用工具，嵌套工具调用的中间输出不进入模型上下文，只有 text()/return 结果进入 Transcript；Code Mode 为每段脚本起独立 Worker Thread 跑 QuickJS WASM 虚拟机，默认堆内存上限 64 MiB，受 timeout_ms 与输出 Token 预算约束；文中强调 QuickJS 沙箱隔离的是“模型写的编排脚本”，不是脚本里调用的 bash 工具，一旦调用 bash 或 write，命令在会话指定的 Machine 上以该环境系统权限运行。
  confidence: high
  scope: Pi Roam 的 Code Mode 与沙箱边界（源码与官方文档）
  relation: new
  targets: []
  note: ''
- key: c6
  kind: conclusion
  statement: Pi Roam 的对象层权限不等于沙箱：Place/Thing/Tick 决定人和 Agent 能操作哪些对象、能否使用某台 Machine，但 Agent 一旦获得 bash 的 Work 权限，文件与网络隔离取决于运行命令的操作系统账号和环境，需要 Gondolin micro-VM 等补充隔离。
  evidence: 第 06 节：Place 是工作区树，Thing 是挂在树上的类型化对象，角色（Viewer/Participant/Editor/Admin）只给档位，真正决定能干什么的是 Tick；第 09 节：官方发布文章明确 Alpha 首发版默认没有给 Agent 的 Shell 加内置沙箱，Roam 的权限在“对象层”生效，Agent 获得某台 Machine 的 bash Work 权限后能读写哪些文件、连哪些内网端口取决于操作系统账号和环境；Gondolin 插件用本地 Linux micro-VM 提供只读/按需挂载、域名白名单、密钥不进 Guest 等隔离。
  confidence: high
  scope: Pi Roam Alpha 权限模型与官方安全边界说明
  relation: supports
  targets:
  - C-068
  note: 补充了 Pi Roam 对象层权限与 Shell 隔离分层的案例，与 C-068“Bash 沙箱不是严格安全边界”一致。
- key: c7
  kind: practice
  statement: Pi Roam 的插件自扩展闭环由三部分组成：Agent 用 pi.docs 按章节读系统说明，用 pi.control 创建/修改/apply 插件，Chord 按 Server→Worker→浏览器顺序滚动热重载（新代码失败则旧代码继续运行）；但表与文档迁移只向前、不提供降级迁移，生产数据模型不能像 UI 那样随手回滚。
  evidence: 第 07 节：pi.docs 提供 pi__docs__tools__list 与 pi__docs__tools__read，Agent 先列大纲再按章节读；在拥有 Work on This device 的前提下可调用 pi__control__plugins__new 新建插件、修改 TypeScript/React 后调用 pi__control__plugins__apply 热更新；Chord 用 esbuild 重建变化的 Facet，按 Server→正在运行的 Worker→浏览器页面脚本顺序推出新版本，新代码失败时旧代码继续跑；文中同时指出表和文档迁移只向前，表版本从 1 升到 2 后旧代码会拒绝打开版本 2 的存储。
  confidence: high
  scope: Pi Roam 插件体系与热重载机制（源码核对）
  relation: new
  targets: []
  note: ''
claim_effects:
- key: c1
  relation: new
  claim_id: C-120
  targets: []
- key: c2
  relation: supports
  claim_id: null
  targets:
  - C-031
- key: c3
  relation: new
  claim_id: C-121
  targets: []
- key: c4
  relation: supports
  claim_id: null
  targets:
  - C-106
- key: c5
  relation: new
  claim_id: C-122
  targets: []
- key: c6
  relation: supports
  claim_id: null
  targets:
  - C-068
- key: c7
  relation: new
  claim_id: C-123
  targets: []
open_questions:
- Pi Roam 仍处 Alpha：配置体系与 Pi CLI 未对齐、Worker 冷启动成本、第三方插件默认可信、Schema 迁移只能向前，长期稳定性待验证。
- 多人在共享会话中的并发编辑与任务派发在真实团队规模下的性能与一致性表现，文中未给出压测数据。
---

## 文章速览

- **研究问题 / 背景**：Earendil 于 2026 年 12 月 21 日开源 Pi Roam Public Alpha，官方定位为“小型 Agent 操作系统”。本文要回答：Pi Roam 与 Pi CLI 是什么关系？支撑其运行的核心机制有哪些？工程落地边界在哪里？
- **方法与材料**：作者以官方仓库主干源码（核对提交 `a6f957f`、`@earendil-works/pi-roam` 版本 1.11.0）和官方文档为准，拆解进程拓扑、Chord、Pi Durable、Code Mode、Places/Things/Ticks 权限、插件热重载与安全边界。部分内容为根据公开机制还原的示例，作者明确说明未猜测未公开代码。

## 核心观点与论证

文章首先纠正一个常见误解：Pi Roam 不是“带多人协作的网页版 Pi CLI”。两者虽在同一 Monorepo、共享模型接入与 Code Mode 等基础包，但 Agent 主循环（pi-durable vs pi-agent-core）和应用运行时（Chord + React vs pi-tui）是两套实现，`apps/roam` 不依赖 `pi-coding-agent` 或 `pi-agent-core`。更准确的关系是同一技术家族下的两条产品线：一条把终端 Coding Agent 做深，一条探索 Agent 原生的共享应用平台。

随后文章按“进程拓扑 → 对象与同步 → 任务恢复 → 工具与 Code Mode → 权限模型 → 插件与热重载 → 安全边界”逐层展开，核心主张是：Pi Roam 把三件常被混在一起的事拆开——Chord 管对象与应用组合，Durable 管 Agent 执行语义，Machine 与 Tick 管执行边界。

## 关键结论、数据与事实

1. **进程拓扑**：One Pi per person；Server 是统一入口与权限仲裁点，Worker 之间不直连；一个 Worker 对应一个 Session（含主 Agent 与 Subagent）；Worker 按需拉起、空闲约 5 分钟回收、启动 60 秒未就绪被杀、崩溃按 1 秒翻倍至最高 10 分钟退避恢复；终端进程由 pi-env Daemon 保管，比页面和 Worker 活得更久。
2. **Chord**：Contract/Facet/Reference 统一本地与跨进程调用；Principal 由链路握手确定，权限准入在对象路由和方法层；普通对象状态走“权威提交 → 不可变 Revision → Delta 增量分发”，协作文本另用基于字符 ID 与 Tombstone 的合并机制，服务端事务串行提交。
3. **Pi Durable**：Task/Phase/Checkpoint；恢复发生在阶段边界，未完成 Phase 从头重跑；支持 requestId 去重、Sleeping 状态、所有权树；模型流式响应中断、Deferred 轮询、工具中断、确定性崩溃（restartLimit=5）分别有恢复策略。
4. **Code Mode**：按命名空间按需查询工具，JS 脚本编排，嵌套工具输出不进上下文；QuickJS 沙箱默认 64 MiB 堆、受 timeout 与输出 Token 预算约束，只隔离编排脚本，不隔离 bash。
5. **权限模型**：Place 树 + Thing 类型化对象 + Tick 能力刻度；角色给档位，Tick 决定具体能力；Machine 上区分 Use（人操作）与 Work（Agent 执行）；Agent 初始权限有封顶设计。
6. **插件与自扩展**：约 45 个内置插件目录，六个基础必需插件（pi.sign-in、pi.chrome、pi.things、pi.host-bridge、pi.control、pi.runner）；插件分 server.ts/worker.ts/web.tsx 三端；Agent 可通过 pi.docs/pi.control 读文档、写插件、apply 热重载；表迁移只向前不降级。
7. **安全边界**：Alpha 默认无 Shell 内置沙箱，对象层权限管不到 OS 层文件/网络；Gondolin 插件提供 micro-VM 隔离；默认只监听 127.0.0.1，远程访问需自建隧道或 Radius；登录 Token 服务端只存哈希，Owner Link 一次性且默认 10 分钟有效。

## 对团队 / 业务的启示

- **把状态与执行进程解耦**：Pi Roam 把任务、Transcript、工具状态放在会话 SQLite，Worker 可回收/重建，是“任务不绑死在容器/连接上”的另一种实现样本；但阶段边界恢复意味着副作用要拆到清晰 Phase 或做幂等。
- **工具多时用 Code Mode 控上下文**：按命名空间按需查询、用脚本编排并把中间结果留在脚本内，能避免把所有 Tool Schema 塞进 System Prompt；同时要清楚 QuickJS 沙箱不等于 Shell 沙箱。
- **权限设计下沉到对象路由**：角色只是档位，真正能力由 Tick 决定；准入在服务端方法层执行，不依赖前端隐藏按钮；但对象层权限不能替代 OS/VM 级隔离。
- **插件热重载适合快速迭代，数据迁移要保守**：滚动热重载降低插件迭代风险，但表/文档迁移只向前，生产数据模型需要备份与停服恢复预案。
- **Alpha 阶段定位**：适合作为“下一代可自修改 Agent 工作台”的研究样本或在隔离机器上试验，不建议直接迁移团队核心业务。

## 局限、争议与待验证

- Pi Roam 仍处 Alpha：配置体系与 Pi CLI 尚未对齐，Worker 按需启停有冷启动成本，第三方 Server/Worker 插件默认可信，Schema 迁移只能向前，Shell 原生沙箱依赖 Gondolin 等补充方案。
- 文章部分章节（如看板派发链路）是基于公开机制还原的示例，作者明确表示不是仓库内置插件，也未猜测未公开代码。
- 文中性能与安全结论多来自源码阅读与官方文档，缺少生产规模压测或第三方审计数据。
- 文章包含 AITutor 课程推广与公众号引流内容，属于来源附加信息，不影响主体技术分析。

## 关联阅读

- 专题内 C-031（Agent Runtime 核心是任务生命周期管理）、C-106（Durable Workflow 加幂等性）、C-068（Bash 沙箱不是严格安全边界）与本文机制直接相关。
- [业务中台 Agent 架构设计与落地实践](../../../accounts/beautyarch/articles/2026-12/2026-12-22-业务中台-agent-架构设计与落地实践-3fe2d496.md)：同为 Agent 运行时与工具/权限分层主题。
- [从 Skydive 到 Robot Harness 架构设计拆解](../../../accounts/beautyarch/articles/2026-12/2026-12-20-从-skydive-到-robot-harness-架构设计拆解-ee608917.md)：同一作者对 Harness 架构的拆解。
