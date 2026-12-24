---
schema_version: 1
article_uid: jiagoux:2026-12-23:e04cb397
account: jiagoux
article_title: skills.sh 热榜出现冒牌 Skill，你装的是李逵还是李鬼？
published_at: '2026-12-23T22:11:34+08:00'
source_url: https://mp.weixin.qq.com/s/tS6JCooJj4d523v-Hm8nPQ
article_path: accounts/jiagoux/articles/2026-12/2026-12-23-skills-sh-热榜出现冒牌-skill-你装的是李逵还是李鬼-e04cb397.md
topic: agent-engineering
topic_title: Agent 工程化与上下文工程
analyzed_at: '2026-12-24T10:40:00+08:00'
ingested_at: '2026-12-24T10:10:37+08:00'
analyzer: workbuddy-daily-auto
summary: skills.sh 热门 Skill 遭冒牌投毒，纯文本 SKILL.md 也能被 Agent 执行；仅查安装来源不够，锁定审过的 commit、核对每个 Agent 目录副本、限制运行时权限才是可验证防线。
key_points:
- LeaderboardCoup：33 个 surge.sh 站点 3,778 份假 Skill 刷榜，6.73 万安装的榜首并非 Vercel 官方仓库版本；部分 GitHub -kit 仓库后门藏在高仿依赖且运行后原地覆盖文件。
- 作者实测 Vercel Skills CLI 1.12.2：同名 Skill 在多个 Agent 目录有独立副本时，list 只校验其中一条路径；全局安装也不做本地内容比对，tracked 不能证明全部副本未改。
- 摘要一致只证明文件与清单一致；若发布者已不可信，校验 SHA-256 全绿也没用。要锁住审过的版本，应固定 commit 哈希、启用 --frozen-lockfile，并用最小提交冷却期/签名验证挡快闪投毒。
- Claude Code 等客户端支持 SKILL.md 的 ! 动态命令：加载阶段即可执行且不走普通 PreToolUse Hook，需要 PreSkillShellCommand Hook、disableSkillShellExecution 与托管权限规则限制。
- 企业应限制 `allowed-tools` 预放行并关闭不必要的 `!` 命令执行；沙箱或云端环境不等于安全：内置沙箱默认仍可读本机不少路径，注入了凭据的云端同样可能外泄。
claims:
- key: c1
  kind: fact
  statement: skills.sh 热榜遭冒牌 Skill 刷榜：JFrog 报告 LeaderboardCoup 活动中，33 个免费 surge.sh 站点挂了 3,778 份假 Skill、榜单累计显示约 1.01 亿次安装，另有 488 个 -kit 结尾 GitHub 仓库合计 6,247 份样本；榜单数字存在刷量痕迹，不能直接当成实际中招规模。
  evidence: 文中转述 JFrog 与 Vercel 安全公告：热门榜首 vercel-react-best-practices 挂 6.73 万次安装却来自 vercel-react-kit[.]surge[.]sh 而非 Vercel 官方仓库；195 条热榜记录均来自 *.surge.sh 且呈刷量特征。
  confidence: medium
  scope: 2026-12-21 至 12-23 的 skills.sh 事件；数据来自 JFrog 与 Vercel 公开报告
  relation: new
  targets: []
  note: ''
- key: c2
  kind: conclusion
  statement: Skill 供应链风险不能只靠「文件摘要一致」或平台审计徽章兜底：摘要一致只说明文件与清单对得上，若发布者不可信，校验一万次 SHA-256 仍会装进毒包；审计绿标也未必对应实际拉取的 commit。
  evidence: JFrog 从五个 surge.sh 站点各下的恶意 Skill 压缩包，SHA-256 与清单全对得上却含同一窃密加载器；OrbitWalrusWeb8/agent-skills-kit 的 17 份 Skill 在 12-22 23:49 之后 9 分钟（提交 764c262）被批量加入恶意脚本，页面仍显示三项审计通过。
  confidence: medium
  scope: 基于 JFrog 报告与 skills.sh 页面展示的案例，属于作者调查结论
  relation: supports
  targets:
  - C-007
  note: 补充了第三方 Skill 分发链路的实际投毒案例，佐证安全扫描/质量检查不能替代来源与版本校验。
- key: c3
  kind: practice
  statement: 本机排查已装 Skill 时，不能只跑 Skills CLI 的 list 状态：同名 Skill 在多个 Agent 目录各有一份独立副本时，CLI 1.12.2 只校验被记录的那一条路径，全局安装也不做本地内容比对，需要逐个目录打开比对并沿线追查软链接。
  evidence: 作者搭建干净环境实测 Skills CLI 1.12.2：用 --copy 给 Claude Code 和 Codex 各装一份 release-notes，只把 Claude Code 副本的 format.txt 改成 HTML，list 仍显示 tracked；src/agents/installer.ts 与 list-state.ts 按「范围+名字」合并，path 只有一个；-g 全局安装改文件后仍为 tracked。
  confidence: high
  scope: Skills CLI 1.12.2 的行为（作者实测），后续版本可能修复
  relation: new
  targets: []
  note: ''
- key: c4
  kind: conclusion
  statement: 纯文本 SKILL.md 成为新的代码执行入口：Skill 可以用 Claude Code 的 ! 动态命令在加载阶段直接执行且不走普通 PreToolUse Hook，也可以用 allowed-tools 预放行 Bash，因此需要专门的 Hook、托管权限和禁用开关做运行时收口。
  evidence: '文中引用 Claude Code 官方文档：`!` 语法在加载渲染阶段执行、不弹权限框，且不走普通 `PreToolUse` Hook，另配 `PreSkillShellCommand` Hook；攻击者在冒牌 `SKILL.md` 中写入 `!` 执行行和 `allowed-tools: Bash(node *), Bash(npx *)`；作者建议用 `disableSkillShellExecution: true`、`allowManagedPermissionRulesOnly` 与 `PreSkillShellCommand` Hook 限制。'
  confidence: high
  scope: Claude Code 等会执行 Skill 动态命令的 Agent 客户端；依据官方文档与 JFrog 样本
  relation: supports
  targets:
  - C-068
  note: 补充了 Skill 加载阶段 ! 命令绕过普通 Hook 的具体路径与缓解手段，佐证执行面隔离与权限边界仍需系统级控制。
- key: c5
  kind: practice
  statement: 企业要锁定审过的 Skill 版本，需三层机制接力：固定 commit 哈希并启用 --frozen-lockfile（辅以最小提交冷却期与 GitHub 签名验证），按来源与逐文件清单核对 SHA-256，并用权限规则限制执行面与数据访问；沙箱或云端环境不能自动保证敏感数据安全。
  evidence: 文中建议把 git.minimumAge 设为 7 天（10080 分钟）挡住快闪投毒；指出内置沙箱默认仍可读本机不少路径、云端环境注入凭据同样有外泄风险，隔离还需拒绝读取规则、移除真实凭据与收紧出网白名单。
  confidence: medium
  scope: '使用外部 Skill 的研发团队；部分依赖 PR #3301 尚未随 npm 版本发布'
  relation: new
  targets: []
  note: ''
claim_effects:
- key: c1
  relation: new
  claim_id: C-089
  targets: []
- key: c2
  relation: supports
  claim_id: null
  targets:
  - C-007
- key: c3
  relation: new
  claim_id: C-090
  targets: []
- key: c4
  relation: supports
  claim_id: null
  targets:
  - C-068
- key: c5
  relation: new
  claim_id: C-091
  targets: []
open_questions:
- skills.sh 三家扫描器究竟扫描了哪个 commit，公开材料未给出答案。
- 'Skills CLI PR #3301 的最小提交冷却期与签名验证尚未随正式 npm 版本发布，其实际拦截效果待验证。'
- 事件影响范围与安装量多为榜单自报数据且刷量明显，真实受影响主机规模未知。
---

## 文章速览

- **研究问题 / 背景**：2026 年 12 月下旬，skills.sh 热榜被冒牌 Skill 刷榜（JFrog 报告 LeaderboardCoup 活动）。作者追问：如何确认装到本机的 Skill 就是审过的那一份，以及排查时官方 CLI 是否靠得住。
- **方法与材料**：作者综合 JFrog 调查报告、Vercel 安全公告、Claude Code 官方文档与 Vercel Skills CLI 源码（1.12.2），并亲自在干净环境做了对照实验（两个 Agent 各装一份测试 Skill、反复改文件后跑 `skills list -p --json`）。

## 核心观点与论证

文章先还原事件：冒牌 `vercel-react-best-practices` 以 6.73 万安装登顶热榜，来自免费静态站 `surge.sh`；JFrog 统计 33 个站点 3,778 份假 Skill、488 个 `-kit` 仓库 6,247 份样本。随后作者亲测 Vercel 自家 CLI，发现同名 Skill 在多个 Agent 目录各有独立副本时，`list` 只校验被记录的那条路径，全局安装也不做本地内容比对——这意味着官方排查工具同样可能漏掉另一份副本。

接着文章解释票榜与审计绿标的局限：Skills CLI 支持任意静态站（`/.well-known/skills/index.json`）安装、热榜依赖匿名遥测计数，刷量零成本；`OrbitWalrusWeb8/agent-skills-kit` 在提交加入恶意脚本后页面仍显示三项审计通过。夜间作者拆解执行机制：`SKILL.md` 的 `!` 动态命令在加载阶段直接执行、不走普通 `PreToolUse` Hook；恶意脚本藏进高仿依赖（如 `@tsconfig/strictest`）并在运行后原地覆盖自身。

最后给出防线：锁定审过的 commit 与 `--frozen-lockfile`、最小提交冷却期与 GitHub 签名验证、来源与逐文件清单核对、权限规则与 Hook 收口，并提醒沙箱和云端环境不能自动保证安全。

## 关键结论、数据与事实

- **事件规模**：33 个 `surge.sh` 站点 3,778 份假 Skill、榜单累计约 1.01 亿次安装；488 个 `-kit` 仓库 6,247 份（349 个可访问仓库中确认 4,628 份含恶意加载器）；存在明显刷量特征，不能直接当作中招主机数。
- **CLI 1.12.2 实测**：`--copy` 模式下两个 Agent 副本只改其一，`skills list` 仍报 `tracked`；源码按「安装范围 + Skill 名字」合并，`path` 只有一个。
- **执行机制**：`!` 动态命令加载阶段执行、不走 `PreToolUse` Hook；`allowed-tools` 可预放行 `Bash(node *)`、`Bash(npx *)`；变种 12-21 之后开始跨平台回传主机信息。
- **缓解建议**：`git.minimumAge`（如 7 天 = 10080 分钟）与 `git.verifiedOnly`（PR #3301，尚未随 npm 版本发布）；`disableSkillShellExecution: true`、`allowManagedPermissionRulesOnly`、`PreSkillShellCommand` Hook。

## 对团队 / 业务的启示

可直接转化为三条团队规范：1）任何外部 Skill 入库前固定审过的 commit 并启用 `--frozen-lockfile`；2）排查已装 Skill 时不能只看 `skills list` 状态，要逐个 Agent 目录打开比对并核对锁文件与文件清单；3）在托管配置中关闭不必要的 `!` 命令执行与 `allowed-tools` 预放行，并用 Hook 记录或拦截。落地前提是团队使用 Claude Code / Skills CLI 等会读取 `SKILL.md` 的客户端；对只用内部维护 Skill 的团队，重点应放在权限收口与凭据最小化。

## 局限、争议与待验证

- 事件规模数字来自 JFrog/Vercel 公开报告与平台榜单，其中榜单计数有明显刷量，实际受影响范围未知。
- 三家扫描器究竟扫描了哪个 commit 公开材料未给出；`OrbitWalrusWeb8` 仓库下架后是否彻底失效也待验证。
- 文中部分缓解手段依赖尚未发布的 PR #3301，其效果还未被社区验证。
- 文章末尾有公众号/技术群引流信息，属平台常规文末内容，不影响正文技术判断。

## 关联阅读

- 佐证 [C-007](../claims.yaml)（Skill 质量检查与安全扫描无法判断业务规则）、[C-068](../claims.yaml)（Claude Code Bash 沙箱不是严格安全边界）。
- 相关：[C-009](../claims.yaml)（企业级 Skill 应版本化验证与发布）、[C-063](../claims.yaml)（工具选型按复用范围）、[C-076](../claims.yaml)（完成标准需机制强制）。
- 延伸：同为 Skill 安全主题的《从误删邮箱到 Skill 投毒：OpenClaw 安全到底该怎么做》《Claude Skills 架构拆解：渐进披露、运行时与安全沙箱》。
