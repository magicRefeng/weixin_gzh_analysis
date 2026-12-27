---
schema_version: 1
article_uid: jiagoux:2026-12-26:40112b83
account: jiagoux
article_title: 为了让 Claude Code 和 Codex 并行干活，Theo 给每个会话配了一块屏幕
published_at: '2026-12-26T22:38:02+08:00'
source_url: https://mp.weixin.qq.com/s/YQQZxxPtz5blvrPOZ8YgZw
article_path: accounts/jiagoux/articles/2026-12/2026-12-26-为了让-claude-code-和-codex-并行干活-theo-给每个会话配了一块屏幕-40112b83.md
topic: agent-engineering
topic_title: Agent 工程化与上下文工程
analyzed_at: '2026-12-27T10:35:00+08:00'
ingested_at: '2026-12-27T10:21:42+08:00'
analyzer: WorkBuddy 自动任务
summary: 多 Agent 同机并行的瓶颈在桌面/浏览器串屏与进程复用：每个启动入口要一致配置独立用户数据目录与首跑参数、按会话管理虚拟屏幕生命周期，且分屏只隔离显示层不是安全边界。
key_points:
- Chrome 在 Linux 按用户数据目录找已有实例，两个 Agent 共用默认目录时，第二个网址会被第一个实例接走、开到别的屏幕上。
- 只补 --user-data-dir 不够：新目录要再走一遍首次启动流程，默认命令不带 --no-first-run 就会被服务条款弹窗拦死，窗口开对了网页却没加载。
- 虚拟屏幕跟随桌面 MCP 控制连接按需创建与回收；资源池复用要防旧进程回写，且不能只信屏号（X 服务重建后屏号可能不变）。
- 分屏只隔开显示层：所有 Agent 共用 Linux 账号且免密 sudo，一个 Agent 被提示词注入就可能读到其他任务的 Chrome 目录与凭据。
- 回归测试要照着 Agent 日志里的真实命令跑，替它补开关会掩盖故障；t3os 仍是早期 Alpha，作者自测的倍数无第三方基准。
claims:
- key: c1
  kind: conclusion
  statement: 多 Agent 在同一台机器并行时，Chrome 等单实例应用会按用户数据目录把请求串到别的会话：所有启动入口都必须配同一套独立用户数据目录与首跑参数，否则窗口可能开在别的屏幕上。
  evidence: 文章以 t3os 0.0.4 为例：`open_url` 按屏号配了独立的 `--user-data-dir`，但 `launch` 直接跑 `/usr/local/bin/google-chrome`，包装脚本只补了 `--maximized`（提交 dcbf156），两个会话共用默认 `~/.config/google-chrome`，日志出现 `Opening in existing browser session.`；补丁 cb6253d 只看目录是否存在就补参数，去掉 `--no-first-run` 后 5 次窗口都对但网页 0 次加载，0.0.6 才先问后台核对屏幕活跃再补齐 `--user-data-dir`、`--no-first-run`、`--no-default-browser-check`、`--password-store=basic`。
  confidence: high
  scope: 同一台 Linux 主机上多个 Agent 使用独立虚拟屏幕（Xvnc）；Chrome/Chromium ProcessSingleton 机制与 t3os 0.0.4–0.0.6
  relation: new
  targets: []
  note: ''
- key: c2
  kind: practice
  statement: 多 Agent 共用的机器上，虚拟屏幕应按会话按需创建、随控制连接回收，资源复用时同时校验进程、目录与屏幕身份，不能只看屏号。
  evidence: '文章描述 t3os 的机制：首次调用桌面 MCP 时守护进程拉起独立 Xvnc 与 Openbox，控制连接一断就回收；回收时用 `pidfd` 锁定进程并核对 `/proc/<pid>/stat` 启动时间，再分配前若旧目录删不干净就跳过该屏号，启动 Chrome 前查 `t3os-space list` 确认屏幕归属；并指出 PR #132 暴露的问题——X 服务挂掉重建后新屏幕可能仍叫 `:101`，必须连同守护进程连接一起比对。'
  confidence: medium
  scope: 't3os v0.0.6 的多 Agent 桌面与进程管理；PR #132 截稿时尚未合入'
  relation: new
  targets: []
  note: ''
- key: c3
  kind: conclusion
  statement: 分屏只隔离显示层而非安全边界：多个 Agent 共用系统账号与免密 sudo 时，任一 Agent 被提示词注入就可能读到其他任务的浏览器目录与凭据。
  evidence: 文章在“谁能读到登录凭据”一节明确：两个 Agent 各有一套 Chrome 目录，但所有 Agent 都能免密使用 sudo，一旦某个 Agent 被网页里的恶意提示词诱导，就可能读到其他任务的文件和凭据；文章给出的边界是“需要彼此保密的两家客户后台，不适合放在这台机器上跑”，并提醒直接调用 `/usr/bin/google-chrome-stable` 会绕开包装脚本。
  confidence: high
  scope: t3os 同一台机器、同一 Linux 账号下运行的多个 Agent；需要彼此保密的任务不适用
  relation: supports
  targets:
  - C-068
  note: 与 C-068“Bash 沙箱不是严格安全边界”方向一致，补充了同机多 Agent 场景下账号共享与免密 sudo 的具体越权路径。
- key: c4
  kind: practice
  statement: 回归测试必须照着 Agent 日志里的真实命令跑：替它补上跳过引导的参数会掩盖“窗口对了网页没加载”这类故障。
  evidence: 文章记录 narekntm 在 Proxmox 虚机里去掉 `--no-first-run` 直接跑 `google-chrome "$url"`：窗口 5/5 开对，目标网页 0/5 加载；补丁加上 `--no-first-run` 后恢复 5/5。原始复现命令恰好带了 `--no-first-run`，把普通命令会被欢迎页卡死的盲区遮住了。
  confidence: medium
  scope: t3os 0.0.5/0.0.6 的浏览器启动脚本复测；可迁移到其他“用开关跳过引导”的端到端测试
  relation: new
  targets: []
  note: ''
- key: c5
  kind: fact
  statement: t3os 以“不登个人邮箱/网银、公网只留 SSH 与 Tailscale”作为外层防线，但默认所有 Agent 共用系统账号并开放免密 sudo，早期 Alpha 也不做磁盘加密。
  evidence: 文章“旧电脑怎么跑多个 Agent”一节：机器上不登个人邮箱、网银和密码管理器，公网只留密钥 SSH 和 Tailscale，防火墙放弃 ufw 改用 nftables；“谁能读到登录凭据”一节明确所有 Agent 都能免密使用 sudo、Chrome 目录归同一 Linux 用户；存储一节写明磁盘不加密。
  confidence: high
  scope: t3os v0.0.6 的默认配置与作者自述；Alpha 阶段
  relation: new
  targets: []
  note: ''
claim_effects:
- key: c1
  relation: new
  claim_id: C-102
  targets: []
- key: c2
  relation: new
  claim_id: C-103
  targets: []
- key: c3
  relation: supports
  claim_id: null
  targets:
  - C-068
- key: c4
  relation: new
  claim_id: C-104
  targets: []
- key: c5
  relation: new
  claim_id: C-105
  targets: []
open_questions:
- 多 Agent 共用桌面或用户账号的边界问题，在云端按会话独立沙箱的方案里是否同样存在？
- '屏号复用与截图竞态（PR #132）在合入后能否彻底消除身份混淆？'
- t3os 的作者自测数字（工具调用错误减少 70%+、UI 任务最高 2 倍）是否能在同任务同模型的第三方基准上复现？
---

## 文章速览

- **研究问题 / 背景**：让 Claude Code 与 Codex 在同一台机器上并行跑多个分支时，会出现两端共用一个桌面、焦点互相抢走导致截图失败的问题。T3 Code 作者 Theo Browne 于 12 月 26 日发布 t3os（0.0.4–0.0.6），把一台闲置 x86_64 机器变成 Agent 专用工作机，为每个会话按需分配虚拟屏幕。
- **方法与材料**：作者（若飞/架构师）沿 t3os 的社区 issue 与 PR（#51、#77、#80、#132）复盘了一个真实故障链：从 Chrome 串屏，到“窗口开对了网页却没加载”，再到屏号复用与凭据隔离；并引用作者自测数字与四类运行环境的对比。

## 核心观点与论证

文章的主线是一连串“看起来修好了”与“其实没修好”的对照：

1. **串屏**：`open_url` 与 `launch` 两个入口给 Chrome 的启动参数不一致——前者按屏号配了独立 `--user-data-dir`，后者直接跑 `google-chrome`，两个会话都扎进默认目录。Chromium 的 `ProcessSingleton` 在 Linux 上靠用户数据目录定位已有实例，第二个没法在 `:102` 上真正开出新窗口，网址被 `:101` 的实例接走。
2. **补丁补错了一半**：第一版补丁（PR #77）只看“目录是否已存在”就给 `--user-data-dir`。但新目录意味着要再走一遍首次启动流程，默认命令不带 `--no-first-run` 时，Chrome 的《附加服务条款》弹窗会把网页拦在门外——窗口 5 次开对，目标网页 0 次加载。
3. **正确做法是补齐一整套开关**：0.0.6 改为先向后台核对屏幕是否活跃，再一次性补齐 `--user-data-dir`、`--no-first-run`、`--no-default-browser-check`、`--password-store=basic`，同时对自定义目录、无头模式和主屏 `:99` 保持原样。
4. **资源复用要防身份混淆**：屏幕按需创建、随控制连接回收；回收时用 `pidfd` 锁进程并与启动时间核对，再分配前若旧目录删不干净就跳过屏号，启动前查归属。但 PR #132 指出“只比屏号”不够：X 服务重建后新屏仍可能叫 `:101`，必须连同控制连接比对。
5. **边界**：分屏只隔开显示层，系统账号仍然共用且免密 sudo；需要彼此保密的客户后台不适合放在这台机器上跑。

## 关键结论、数据与事实

- 补丁对照（narekntm 的 Proxmox 复测）：去掉 `--no-first-run` 的裸命令，窗口 5/5 开对、目标网页 0/5 加载；加上该参数后 5/5 加载成功。维护者在 Ubuntu 26.04 容器用不带额外参数的 `google-chrome <url>` 连测 40 次，40 次全部加载成功。
- 作者自测的启动参数测试共 21 组；最终 PR 跑过 157 项测试、ShellCheck 和私有检查（防火墙测试与整机安装测试未做）。
- 作者自述收益：相比 macOS 工具调用错误减少 70%+、权限错误归零、UI 类任务最高快到 2 倍、并行 Agent 最高 3 倍——**没有同任务同模型同预算的第三方基准**。
- 存储与配置取舍：早期用 VDO 压缩去重省一半空间但写入与 Git 快照耗时涨到约三倍，改回单一 XFS 卷；T3 Code 状态库单独划卷；Ubuntu 26.04 Server + Bash，因为模型对 GNU 工具链最熟悉。
- t3os 仍处早期 Alpha，README 写明“如果你只有一台电脑，别用它”。

## 对团队 / 业务的启示

- **对多 Agent 并行的直接可迁移经验**：本机同时跑多个 Coding Agent 时，要逐个核对每个启动入口（CLI 包装脚本、桌面 MCP、IDE、直接调用二进制）是否指向同一套隔离配置，而不是只看其中一个入口修好了。
- **测试纪律**：复现与回归测试要保留 Agent 日志里的原始命令，不要在测试脚本里替它补开关（`--no-first-run`、跳过鉴权等），否则会掩盖真实路径上的失败。
- **资源池复用**：任何“可复用的资源编号”（屏号、PID、容器名）都要连同生命周期身份一起校验，否则旧任务残留会污染新任务。
- **安全边界要分清**：分屏是“防踩脚隔板”，不是“防越权安全墙”；同机多 Agent 若共用账号，只能跑彼此信任的任务，真正隔离要上降级到账号/宿主/沙箱级别。

## 局限、争议与待验证

- 所有收益数字都是作者自测，无第三方独立基准；样本、任务类型未公开。
- PR #132（屏号复用竞态）截稿时未合入，文章描述的“完整状态比对”还是提案状态。
- t3os 是证据的载体，作者自述其为早期 Alpha，部分特性（ARM、加密、快照）缺失。
- 文章为技术评论，观点来自社区 issue/PR 与源码阅读，未做独立复现实验（除作者转述的 21 组参数测试与容器 40 次复测）。

## 关联阅读

- [C-068](../README.md)：Claude Code 的 Bash 沙箱不是严格安全边界，需要 Cloud Session 把执行面移到一次性机器隔离凭据——本文对“分屏不等于安全边界”提供了同机多 Agent 的补充证据。
- [C-020](../README.md)：Serverless Harness 需要让任务独立于客户端连接、凭据留在沙箱之外——与本文账号共用的风险方向一致。
- 同号近期文章：《Claude 和 Gemini，写代码水平差不多，为什么用起来差别这么大？》（授权边界与异步回执）、《Claude Code 作者 Boris 公开了新工作流》（云端与本机分工的对比）。
