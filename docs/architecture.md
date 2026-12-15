# 架构评估与设计说明

## 1. 对原始方案的评估

原始设想可以概括为：

```text
accounts.md
<公众号>/
  <文章原文>/YYYY-MM/YYYY-MM-DD-标题.md
  <分析结果>/
    <专题>/
    <专题>.md          # 与专题目录同级的汇总
```

方向是对的：**按来源隔离原文、按年月归档、用日期 + 标题命名、按专题沉淀分析、用汇总文件做学习入口**。但直接落地会在“多公众号、持续更新、自动维护汇总”这三个条件下暴露五个结构性问题。

| # | 原始设计 | 问题 | 结论 |
| --- | --- | --- | --- |
| 1 | 每个公众号目录下同时放原文和分析结果 | 原文是**不可变档案**，分析是**持续演进的知识**，两者生命周期不同；更关键的是，同一专题会被拆散到 N 个公众号目录里，无法形成跨账号的专题汇总，专题命名也会各自漂移（如 `AI-Coding`、`AI编程`、`VibeCoding`） | **不建议**。改为“原文按来源归档，分析按专题组织”；每个公众号用生成的 `INDEX.md` 做导航，不复制分析 |
| 2 | 专题汇总文件与专题目录同级，放在分析结果根目录 | 专题目录与汇总文件靠命名约定配对，改名/移动容易断；专题一多，根目录混杂“目录 + 文件”；GitHub 浏览专题目录时也看不到汇总 | **不建议**。汇总收敛为 `analysis/topics/<topic>/README.md`，与专题同目录；`analysis/README.md` 只做跨专题总览 |
| 3 | 原文文件名为 `YYYY-MM-DD-标题.md` | 标题含 `/ : ? * \ | " < >` 或超长时会跨平台失败；同一天发多篇、标题重复、标题修订都会冲突；标题被改写后链接全部失效 | **需要加固**。使用 `YYYY-MM-DD-<清洗后的标题>-<URL哈希8位>.md`，完整原标题保存在 front matter |
| 4 | 自动归纳专题，不存在就新建 | 判定逻辑本身合理，但没有注册表和别名约束时，模型会把同义主题反复建成新专题，导致知识碎片化；自动新建的专题也缺少复核点 | **保留自动创建，加约束**。`taxonomy/topics.yaml` 维护 slug、标题、说明、别名；ingest 自动登记新专题，并在提交摘要/任务报告中标注供人工复核 |
| 5 | 汇总文件由人或模型直接改写 | 过时、重复、冲突信息没有结构化状态：模型可能静默覆盖旧结论，下一篇文章又无法准确知道“现在有哪些结论、编号是什么、谁和谁冲突”；冲突删除后也无法追溯 | **需要账本**。每个专题用 `claims.yaml` 保存结构化结论、来源、替代链、冲突关系与变更日志；`README.md` 汇总由账本生成，不手工编辑 |

另外还有三个原始描述未覆盖、但持续运行必须补齐的环节：

- **入口与去重**：需要一个 `inbox/` 暂存区，以及规范化 URL + 正文哈希的去重；跨账号转载要显式记录 `repost_of`。
- **来源标注**：每一条结论都要能追到“公众号 + 发布日期 + 原文 + 分析文件”，而不是只在汇总里写一句“来自某文”。
- **校验与自动任务**：自动生成的文件、账本与分析文件之间需要机器可校验，否则几周后仓库就会进入“半自动、半手工、互相矛盾”的状态。仓库不配置 GitHub Actions，由 WorkBuddy 每日自动任务在提交前执行 `validate` 与测试。

## 2. 修正后的总体结构

核心原则：**原文按来源归档（source-partitioned），分析按专题组织（topic-partitioned），汇总从账本生成（ledger-generated）**。

```text
wechat-tech-watch/
├── README.md                          # 仓库入口与快速开始
├── accounts.md                        # 公众号注册表（唯一来源，Markdown 表格）
├── inbox/                             # 新文章暂存区（采集器/人工投递）
│   └── <account-slug>/
│       ├── <自由文件名>.md             # 原文（front matter + 正文）
│       └── <同名>.analysis.md          # 分析（front matter 结论 + 正文分析）
├── accounts/
│   └── <account-slug>/
│       ├── INDEX.md                   # 自动生成：该账号全部文章、专题与分析状态
│       └── articles/
│           └── YYYY-MM/
│               └── YYYY-MM-DD-<title-slug>-<hash8>.md
├── analysis/
│   ├── README.md                      # 自动生成：跨专题总览
│   └── topics/
│       └── <topic-slug>/
│           ├── README.md              # 自动生成：专题学习汇总（核心观点/结论/事实/争议/替代）
│           ├── claims.yaml            # 自动维护：机器可读结论账本
│           └── analyses/
│               └── YYYY-MM/
│                   └── YYYY-MM-DD-<account-slug>-<title-slug>-<hash8>.md
├── taxonomy/
│   └── topics.yaml                    # 专题注册表：slug、标题、说明、别名、关键词
├── templates/                         # 原文/分析暂存模板
├── prompts/
│   └── analyze-article.md             # 分析 Agent/人使用的标准提示词
├── docs/
│   ├── architecture.md                # 本文件：评估与设计
│   ├── naming.md                      # 命名规则
│   ├── workflow.md                    # 入库、更新、冲突处理与修订流程
│   └── workbuddy-automation.md        # WorkBuddy 每日自动任务契约
├── .env.example                       # 自动任务环境变量名示例
├── scripts/
│   ├── repo.py                        # CLI 入口
│   ├── cloud_sync.sh                  # 自动任务启动同步门禁
│   └── wxrepo/                        # 入库、账本、渲染、校验实现
├── tests/                             # 端到端测试
├── requirements.txt
└── .gitignore
```

### 与原需求的对应关系

| 原始要求 | 修正后的实现 | 说明 |
| --- | --- | --- |
| 包含公众号列表 Markdown | `accounts.md` 表格 + `taxonomy` 注册 | 机器解析的表格由 `<!-- ACCOUNTS:START/END -->` 包裹；`add-account` 维护 |
| 按公众号建目录，含原文和分析 | `accounts/<slug>/` 存不可变原文与 `INDEX.md`；分析统一放 `analysis/topics/` | **有意调整**：账号页通过索引链接到分析，避免专题被账号割裂和重复存储 |
| 原文按年月分组，文件名含日期和标题 | `accounts/<slug>/articles/YYYY-MM/YYYY-MM-DD-<title-slug>-<hash8>.md` | 年月取发布时间在 `Asia/Shanghai` 下的 `YYYY-MM`；文件名含清洗后的标题 |
| 分析按内容归纳专题；已有则归入，不存在则新建 | 分析人/LLM 依提示词判定；`ingest` 校验专题注册表，不存在则自动登记并创建目录与汇总 | 新建专题自动完成，并在提交摘要/任务报告中标注供人工复核边界与别名 |
| 每个专题目录存放相关分析文件 | `analysis/topics/<topic>/analyses/YYYY-MM/` | 按年月分组，避免单目录文件过多；文件名带账号前缀，专题内唯一且可读 |
| 分析结果根目录下维护与专题目录同级的汇总文件 | `analysis/topics/<topic>/README.md` + `analysis/README.md` 总览 | **有意调整**：汇总与专题同目录，GitHub 进入目录即见；总览页保留全局入口 |
| 汇总整合核心观点、关键结论、重要信息，并标注公众号、发布日期、原文来源 | 自动生成第 1–2 节，表格每行带 `ID`、类型、置信度、适用范围与来源链接（`公众号 日期`） | 来源链接直达原文归档；完整证据在账本与分析正文中 |
| 过时/重复/冲突信息要更新、标记或删除 | `claims.yaml` 用 `supersedes` / `duplicate` / `conflicts` / `supports` 表达；汇总自动重排 | 过时项从当前结论移出并进“已替代”；重复项合并来源不新增结论；冲突项移入“争议与冲突”；不做静默物理删除 |

## 3. 三个关键设计决策

### 3.1 原文不可变，分析与汇总可演进

- 归档原文写入后不再修改。`content_hash`（正文 SHA-256）和 front matter 由 `ingest` 规范化生成；同一 `source_url` 正文变化会被拒绝。
- 分析文件是“某次入库时点”的快照，保留当时的 `claims` 与 `claim_effects`；之后结论的变化体现在账本和汇总中，而不是回改旧分析。账本 `changelog` 为每篇分析记录入库时的 `analysis_hash`，`validate` 据此发现任何对分析档案的静默修改，并比对账本结论与原分析 `claims` 的文本一致性。
- 生成的 `README.md` / `INDEX.md` 顶部有 `AUTO-GENERATED` 注释，`validate` 会校验它们是否与当前状态一致。

### 3.2 专题账本：用关系表达知识演进

`claims.yaml` 中的每条结论（`C-001`、`C-002`…）包含：

- `kind`：`viewpoint`（观点）/ `conclusion`（结论）/ `fact`（事实）/ `data`（数据）/ `practice`（实践）
- `statement`、`evidence`、`confidence`、`scope`（结论成立的条件）
- `status`：`active`（有效）/ `disputed`（争议中）/ `superseded`（已被替代）；由关系自动推导，不手填
- `sources`：`origin`（首次提出）/ `support`（佐证）/ `duplicate`（重复来源），每条来源都带公众号、日期、原文路径、分析路径
- `supersedes` / `superseded_by` / `conflicts_with`：替代链与冲突边
- `history`：`created` / `supported` / `duplicate` / `disputed` / `superseded` / `reopened` 事件与备注

分析文件只提交“对这篇新文章而言成立的结论”及它与旧结论的关系，由 `ingest` 统一改账本。这样可以保证：

1. 结论编号稳定，后续文章可以准确引用；
2. 冲突关系是双向的，不会一边说冲突、另一边仍显示有效；
3. 替代后冲突自动解除；如果被替代的是冲突一方而另一方仍然成立，另一方自动 `reopened` 回到有效；
4. 任何变更都有 `history` 与 `changelog`，可以回答“为什么这条结论被删了/改了”。

### 3.3 自动化的边界：确定性机制与语义判断分离

- **确定性部分（脚本负责）**：命名、归档、URL/正文去重、路径与 schema 校验、账本状态转移、汇总/索引生成、校验与测试。全部可测试、可重复。
- **语义部分（人或 LLM 负责）**：读文章、提炼观点、决定专题归属、选择 `relation` 与 `targets`、写证据与分析正文。由 `prompts/analyze-article.md` 约束；主要内容与步骤保存在 Git，WorkBuddy 自动任务先同步再执行并通过校验后提交。

这样设计的原因是：语义判断可以交给 Agent，但不能让 Agent 直接“重写汇总”。否则过时、重复、冲突的维护规则无法被可靠执行，也无法在出错后审计。当前仓库的 `ingest` 不绑定任何模型 API，任何能读写文件的 Agent（Claude Code、Codex、Cursor 等）或人工都可以产出分析文件，再走同一套入库逻辑。

## 4. 自动新建专题的约束

`taxonomy/topics.yaml` 是专题的注册表：

- `slug`：目录名与账本主键，必须匹配 `^[a-z0-9]+(-[a-z0-9]+)*$`。
- `title`：展示名；`description`：边界说明；`aliases`：同义说法，用于阻止重复建专题；`keywords`：检索辅助。
- `validate` 会检查 slug/标题/别名在全局唯一；如果分析把已有专题的标题或别名当作 `topic` 填，脚本会直接提示应使用的 slug。
- 当 `topic` 不存在且是合法 slug 时，`ingest` 自动登记新专题、创建 `analysis/topics/<slug>/`、空账本与汇总；同时要求分析中给出 `topic_title` 与 `topic_description`。
- 自动创建发生在 WorkBuddy 自动任务的入库提交中；`validate` 会确认标题/别名冲突，提交摘要与任务报告仍须标注新专题，供人工确认边界：是不是真的新主题？是否应合并到已有专题或补别名？

## 5. 为什么没有原样保留“每个公众号目录里放分析”

如果坚持“账号目录下放分析”，有两个折中方案：

1. **物理复制分析到各账号目录**：同一篇文章只属于一个账号时还好，但专题汇总仍然是账号内局部视图；一旦要写跨账号综述，就需要再维护一份全局副本，违背单一来源原则。
2. **账号目录下只放符号链接或索引入口**：本质仍是“分析在专题、账号页做导航”，与本方案一致。本仓库选择生成 `accounts/<slug>/INDEX.md`，兼容度更高（Windows/GitHub 网页都能正常浏览），也避免了符号链接在部分平台上的问题。

因此本仓库把“每个公众号目录包含原文和分析”修正为：**每个公众号目录包含不可变原文与可导航该账号全部分析的索引**。如果未来确实需要账号内视图，建议在 `INDEX.md` 基础上扩展展示，而不是复制分析文件。
