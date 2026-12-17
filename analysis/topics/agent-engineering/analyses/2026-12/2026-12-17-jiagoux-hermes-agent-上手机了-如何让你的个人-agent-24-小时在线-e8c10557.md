---
schema_version: 1
article_uid: jiagoux:2026-12-17:e8c10557
account: jiagoux
article_title: Hermes Agent 上手机了，如何让你的个人 Agent 24 小时在线？
published_at: '2026-12-17T21:57:00+08:00'
source_url: https://mp.weixin.qq.com/s?__biz=MzAwNjQwNzU2NQ%3D%3D&idx=1&mid=2650411255&sn=a73c34503b532b7bdd4144c12a309c96
article_path: accounts/jiagoux/articles/2026-12/2026-12-17-hermes-agent-上手机了-如何让你的个人-agent-24-小时在线-e8c10557.md
topic: agent-engineering
topic_title: Agent 工程化与上下文工程
analyzed_at: '2026-12-18T07:05:00+08:00'
ingested_at: '2026-12-18T06:46:20+08:00'
analyzer: workbuddy-daily-auto
summary: 个人 Agent 24 小时在线的瓶颈在宿主机常驻、远程审批状态机与按变化唤醒，而不是模型单次能连续推理多少步。
key_points:
- Hermes Mobile 只是交互入口，执行和状态留在宿主机 Gateway；同一主机多端共享现场，不同主机之间不会自动同步状态。
- 决定 24 小时在线的是宿主机不休眠、重启后能自启、任务状态可恢复，以及本地路径等桌面假设是否被拆干净。
- 远程审批默认 300 秒超时且沉默不等于同意；异步审批必须把发送失败、过期、他端已处理当显式终态，存活心跳不能当任务进度。
- 全天在线不等于持续调用模型：纯脚本、脚本预检唤醒与外部事件触发可避免每隔几分钟空转烧 Token。
- 远程入口默认只监听回环地址，外网访问需带鉴权的加密隧道；推送通知预览加密不等同于全链路端到端加密。
claims:
- key: c1
  kind: practice
  statement: Personal Agent 的手机端/桌面端应定位为交互入口，执行现场与状态留在宿主机 Gateway：同一主机多端共享工作目录、会话与记忆，不同主机只是列表切换且不会自动同步状态。
  evidence: Hermes Mobile 的 Your Machines 分自托管主机与 Hermes Cloud；官方 Sessions 文档称宿主机后台网关 hermes gateway 负责执行，手机、桌面、网页与外部渠道只是入口；会话存本地 SQLite state.db，记忆由 MEMORY.md/USER.md 承载，Skills、MCP 工具与定时任务挂在宿主机。同一主机可托管多个 profile（同进程数据与配置隔离），不同主机间需显式打包备份和单向迁移。
  confidence: medium
  scope: Hermes Agent v1.0.6 与 Hermes Mobile（2026-12-17 发布），自托管 Gateway 模式
  relation: supports
  targets:
  - C-034
  note: 补充了一个具体工程实现案例：多端共享同一宿主状态，且明确区分同主机多端与多主机不同步。
- key: c2
  kind: conclusion
  statement: 个人 Agent 能否 24 小时在线，主要取决于宿主机是否常开、断电重启后网关能否自动拉起以及错过/中断任务能否正确恢复，而不是模型单次可推理步数。
  evidence: 文章对比 Hermes 与 OpenAI Persistent Mode 后指出：关闭手机 App/浏览器任务仍在宿主机跑，但笔记本合盖休眠会同时挂起进程与网络；宿主机重启或 Gateway 崩溃时进行中的任务会被标为 unknown 且不会自动重试；macOS LaunchAgent 与 Windows 计划任务都要等用户登录桌面后才启动，Linux 则可用 loginctl enable-linger。
  confidence: medium
  scope: 自托管 Hermes Agent；依据官方文档、v1.0.6 源码与社区 issue 推演
  relation: new
  targets: []
  note: ''
- key: c3
  kind: conclusion
  statement: 异步远程审批必须把发送失败、超时、他端已处理定义为显式终态，且等待审批的心跳不能与任务推进心跳复用，否则看门狗会把卡死的调用误判为仍在工作。
  evidence: 'Hermes 默认 approvals.timeout=300 秒，源码注释 Silence is not consent，超时不计入拒绝次数、定时任务/webhook/异步子 Agent 回合默认直接拒绝。Issue #169610 中旧版 v0.23.6 把超时设为 24 小时，Telegram 限流导致审批消息发送彻底失败，前台分支未抛错关闭门禁；同时工具层每 30 秒打活跃心跳刷新不活跃时间，使 1,800 秒看门狗和重启卡死检测均失效，调用挂了近 23 小时直到重启宿主机。'
  confidence: high
  scope: Hermes Agent v0.23.6 的 Telegram 通道实录；同类异步远程审批系统通用
  relation: new
  targets: []
  note: ''
- key: c4
  kind: practice
  statement: 任务生命周期应与客户端连接解耦，但宿主机重启后的未知状态不能盲目自动重试：错过调度时间可按窗口补跑，执行到一半崩溃或消息认领后断连需先核对记录并人工确认。
  evidence: Hermes 关闭客户端任务继续；主机关机错过调度时间时，调度器可按补跑窗口补发（默认周期一半，夹在 2 分钟到 2 小时之间，可禁用）；任务中途崩溃或消息已认领却断开，重启后标 unknown 不自动重试，暂停任务需人工恢复。作者将其类比支付/订单系统：不知道下游是否已产生副作用时不能自动重放。
  confidence: medium
  scope: Hermes Agent 会话与定时任务恢复机制（官方文档 + v1.0.6）
  relation: supports
  targets:
  - C-020
  note: 补充了自托管个人 Agent 的恢复边界：客户端断开不终止任务，但机器崩溃后的 unknown 执行不自动重试。
- key: c5
  kind: practice
  statement: 常驻个人 Agent 应按变化而非固定间隔唤醒模型：纯脚本任务零模型调用，脚本预检返回 wakeAgent:false 时不唤醒模型，有回调的事件走 webhook，并按作业设置推理档位、禁止定时任务内再管理定时任务。
  evidence: 文章算账：每 5 分钟调用一次模型巡检，30 天为 8,640 次推理，单次几千 Token 即可消耗数千万输入 Token。Hermes Cron 提供 no_agent（全程零模型调用）、script + wakeAgent（无变化直接结束，有变化带 context 唤醒）、外部事件 webhook 三条路径，并支持单作业推理档位与在定时任务会话内禁用定时任务管理工具。
  confidence: medium
  scope: Hermes Agent Cron 调度能力（官方文档）
  relation: new
  targets: []
  note: ''
- key: c6
  kind: practice
  statement: 个人 Agent 开放远程入口时，服务应默认只监听 127.0.0.1、对公网监听配鉴权否则拒绝启动，并通过 Tailscale Serve 或 Cloudflare Tunnel 等加密隧道访问；远程通知预览加密（AES-256-GCM）不等同于系统全链路端到端加密。
  evidence: Hermes 内置网页服务默认绑定 127.0.0.1:9120 明文 HTTP，文档禁止直接映射公网并提醒不要误用公开的 tailscale funnel；审批推送经 APNs/FCM 中继，宿主机先加密预览正文，手机本地解密，拿不到密钥或锁屏时退回无正文提醒；官方明确加密范围仅限通知预览。
  confidence: medium
  scope: Hermes Agent 安全与移动连接文档（v1.0.6）
  relation: new
  targets: []
  note: ''
claim_effects:
- key: c1
  relation: supports
  claim_id: null
  targets:
  - C-034
- key: c2
  relation: new
  claim_id: C-058
  targets: []
- key: c3
  relation: new
  claim_id: C-059
  targets: []
- key: c4
  relation: supports
  claim_id: null
  targets:
  - C-020
- key: c5
  relation: new
  claim_id: C-060
  targets: []
- key: c6
  relation: new
  claim_id: C-061
  targets: []
open_questions:
- 宿主常开、移动端入口与远程审批的工程问题，在自有部署或其它开源 Personal Agent 中是否有可复现的对照数据？
- Hermes Mobile 当前 iOS 未上架中国大陆 App Store、Device Access 未开放，对国内团队可用性影响多大？
---

## 文章速览

- **研究问题 / 背景**：coding Agent 常在等待人工确认时停在终端；Hermes Agent 于 2026-12-17 发布手机端 Hermes Mobile，作者想厘清“手机遥控 + 常开宿主机”要真正跑成 24 小时在线服务需要哪些工程条件。
- **方法与材料**：基于 Hermes Mobile 官网文档、Hermes Agent `v1.0.6` 源码（含 `approval/gate.py` 行号）、官方安全/Sessions/Cron/多 Profile 文档，以及 GitHub 社区 Issue #169610、#168775、#171199、#171525 和 PR #171223 的拆解；部分时间线为作者依据文档与源码推演，未实机复现。

## 核心观点与论证

文章先纠正一个直觉：把聊天框搬到手机只是换了入口，个人 Agent 执行的是宿主机上的项目目录、终端进程和后台任务，因此 Hermes Mobile 把“干活的机器”和“发指令、点确认的屏幕”分开——手机、桌面、网页和外部消息渠道都连接宿主机同一个 `hermes gateway`，会话、记忆、Skills、MCP 工具和定时任务都在宿主机侧；不同主机间不会自动同步，想迁移需显式打包备份。

接着文章按“上线之后会踩什么坑”展开：手机连回家需要加密隧道与鉴权；远程审批默认只等 5 分钟，沉默不等于同意，且必须处理发送失败、过期、他端已处理等状态；宿主机离线与客户端离线完全不同，重启后 `unknown` 任务不会自动重试；最后把运行层与推理层拆开，指出网关监听本身不持续产生模型费，烧钱的是按固定间隔盲目唤醒大模型，因此要用脚本预检和事件触发替代空转巡检。

## 关键结论、数据与事实

- **多端边界**：同一主机多端共享现场，可托管多个同进程隔离的 profile；不同主机只是入口列表，状态不自动同步。v1.0.2 的 #168775 记录了手机端收到 `MEDIA:/Users/...` 本地路径无法出图，iOS/Android 还有定时任务 Inbox 入口缺口。
- **审批语义**：`approvals.mode=smart` 先由辅助小模型筛选风险，高危与 `osascript` 等强制人工；默认 `timeout: 300`，超时不记拒绝次数、不触发熔断；cron/webhook/异步子 Agent 回合默认拒绝。`v1.0.6`（PR #171223）修复云中继模式配对成功但推送适配器被过滤的问题。
- **审批卡死案例**：#169610 中旧版把超时设为 24 小时，Telegram 限流使发送失败，而 30 秒活跃心跳把 1,800 秒看门狗不断刷新，工具调用卡了近 23 小时直到重启宿主机；作者据此指出“进程活着”不等于“任务在推进”。
- **离线与恢复**：客户端关闭不影响宿主机任务；笔记本合盖休眠会挂起进程与网络；宿主机重启后中断任务标 `unknown` 不自动重试；错过调度可按周期一半（2 分钟至 2 小时）补跑；macOS/Windows 的网关随用户登录才启动。
- **成本与唤醒**：每 5 分钟调用模型巡检，30 天 8,640 次推理；Hermes Cron 用 `no_agent`、`script`+`wakeAgent`、外部 webhook 三条路径按变化唤醒模型；`Device Access` 虽在插件文档中成型，但官方 FAQ 称公开版 App 暂未开启。

## 对团队 / 业务的启示

1. **先设计宿主与恢复，再谈模型时长**：若要做常驻个人 Agent，应优先确认宿主机电源/休眠策略、开机自启（尤其 macOS/Windows 登录依赖）、任务 ID 与重启后的状态核对流程，而不是只提高模型 max steps。
2. **把审批做成状态机**：远程审批至少覆盖待处理、已同意、已拒绝、超时、发送失败、他端已处理；发送失败要抛出并关闭门禁，审批等待不能复用任务心跳，应单独记录进度或阶段时钟。
3. **用“变化触发”控制推理成本**：把巡检拆成便宜脚本预检 + 有变化才 `wakeAgent`，并给高/低价值任务分推理档位；不给定时任务管理权限以防止递归创建任务失控。
4. **远程访问按生产服务做安全设计**：默认回环监听、外网必须有鉴权与加密隧道；通知预览加密要明确边界，不能对外宣称全链路端到端加密。

## 局限、争议与待验证

- 文章对审批卡死时间线声明“依据官方文档与源码推演，未实机复现”，Issue #169610 也是旧版 v0.23.6 + Telegram 的个案，不能直接推断 v1.0.6 或 Hermes Mobile 仍存在同等问题。
- 成本测算按每 5 分钟固定巡检假设，未计模型供应商缓存折扣、实际巡检频率与 token 用量分布；8640 次为作者示例而非实测。
- 部分产品能力（Device Access）仅见截图和插件文档，官方 FAQ 已说明当前公开版未开启；设备端系统的登录自启行为可能随版本变化。
- 未讨论多用户/多租户共享宿主机的权限隔离、审计与合规要求，多 profile 隔离也仅是同进程配置隔离，不是进程级故障隔离。

## 关联阅读

- 与 [Agent 工程化与上下文工程](../README.md) 相关结论 C-020（任务独立于客户端连接、故障恢复）、C-034（多端一个逻辑身份、多个执行实例）相互印证。
- 可结合 C-039（硬边界交给确定性系统）理解审批门禁与 cron 默认拒绝的设计；与安全治理 C-029（运行状态与业务状态分离）也可互参。
