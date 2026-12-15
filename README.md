# 技术公众号文章归档与专题学习库

> 持续跟踪多个技术类微信公众号：**原文按来源归档，分析按专题组织，汇总从账本自动生成。**

本仓库是一套托管在 GitHub 上的规则与产物库：把“收集文章 → 归档原文 → 提炼分析 → 归纳专题 → 维护可追溯的专题学习汇总”变成可校验、可回溯的流程，而不是依赖某个模型反复手改 Markdown。**GitHub 只用于存储规则与产物，不配置 Actions/自动任务；每天由 WorkBuddy 自动任务拉取最新仓库并执行入库，详见 [`docs/workbuddy-automation.md`](docs/workbuddy-automation.md)。**

## 先评估：原始目录方案是否合理

原始设想的合理部分是：按公众号隔离原文、按年月归档、文件名带日期与标题、按专题沉淀分析、提供专题汇总。这些方向都保留。但有三处不适合直接照搬，已在本仓库中修正：

| 原始设想 | 主要问题 | 本仓库的修正 |
| --- | --- | --- |
| 每个公众号目录下同时放原文和分析结果 | 同一专题被拆进多个账号，无法跨账号汇总；专题命名在各账号内漂移；原文（不可变档案）与分析（演进知识）生命周期混在一起 | **原文按来源归档在 `accounts/<slug>/articles/`；分析按专题集中在 `analysis/topics/<slug>/`**；账号目录只放原文与导航索引 `INDEX.md` |
| 专题汇总文件与专题目录同级，放在分析结果根目录 | 目录与汇总靠命名配对，根目录随专题增多变乱；GitHub 打开专题目录看不到汇总 | **汇总收敛为专题目录内的 `README.md`**；`analysis/README.md` 只做跨专题总览 |
| 模型直接改写汇总来维护过时/重复/冲突信息 | 无稳定结论编号，无法可靠判断“与哪条冲突/替代哪条”；模型容易静默覆盖；无法追溯谁在何时改了什么 | **专题账本 `claims.yaml`** 保存结构化结论、来源、状态、替代链、冲突边与历史；`README.md` 完全由账本与分析生成，`validate` 校验其新鲜度 |

其余加固：文件名使用 `YYYY-MM-DD-<清洗后标题>-<URL哈希8位>.md` 避免非法字符与重名；自动新建专题必须经过注册表别名冲突检查并在提交摘要/报告中标注供人工复核；新增 `inbox/` 暂存与 URL/正文哈希去重。完整评估见 [`docs/architecture.md`](docs/architecture.md)。

## 目录结构

```text
.
├── README.md
├── accounts.md                          # 公众号列表（注册表，唯一来源）
├── inbox/                               # 新文章暂存区（采集器/人工投递）
│   └── <account-slug>/
│       ├── <原文>.md
│       └── <原文>.analysis.md
├── accounts/
│   └── <account-slug>/
│       ├── INDEX.md                     # 自动生成：账号文章列表、专题、分析状态
│       └── articles/
│           └── YYYY-MM/
│               └── YYYY-MM-DD-<title-slug>-<hash8>.md
├── analysis/
│   ├── README.md                        # 自动生成：跨专题总览
│   └── topics/
│       └── <topic-slug>/
│           ├── README.md                # 自动生成：专题学习汇总
│           ├── claims.yaml              # 自动维护：结构化结论账本
│           └── analyses/
│               └── YYYY-MM/
│                   └── YYYY-MM-DD-<account-slug>-<title-slug>-<hash8>.md
├── taxonomy/
│   └── topics.yaml                      # 专题注册表（slug/标题/边界/别名/关键词）
├── templates/                           # 原文、分析暂存模板
├── prompts/analyze-article.md           # 分析 Agent/人的标准提示词
├── .env.example                         # WorkBuddy 自动任务环境变量名示例（真实值只放运行环境/本地 .env）
├── docs/
│   ├── architecture.md                  # 评估与架构决策
│   ├── naming.md                        # 命名规则
│   ├── workflow.md                      # 入库、更新、冲突处理与修订流程
│   ├── workbuddy-automation.md          # WorkBuddy 每日自动任务：同步门禁、采集规则、密钥、提交推送
│   ├── initialization-coverage.md       # 历史初始化：各来源覆盖率、已入库范围与补齐路线
│   └── example-topic-summary.md         # 合成示例：专题汇总版式与关系演进
├── scripts/
│   ├── repo.py                          # CLI：ingest / rebuild / validate / add-account / topics
│   └── cloud_sync.sh                    # 自动任务启动门禁：干净工作区快进到 origin/main
├── tests/                               # 23 个端到端测试（合成数据，不污染真实归档）
└── requirements.txt
```

当前已内置 **7 个追踪账号**（阿里技术、腾讯技术工程、字节跳动技术团队、美团技术团队、架构师、dolphin07、玄姐聊 AGI）与 **6 个专题**（`ai-coding`、`agent-engineering`、`llm-applications`、`search-recsys-algorithm`、`foundation-models`、`architecture-practice`）。截至 2026-12-16 共归档 **261 篇**原文（已分析 62 篇、待分析 199 篇）：已分析的 62 篇包括美团技术团队 11 篇（近三月官网归档全部文章）、腾讯/阿里/字节各 3 篇（微信原文）、dolphin07 19 篇（三个栏目主页全部页签，2026-05-24 至 12-05）、架构师镜像 1 篇与玄姐聊 AGI 2 篇（官方/镜像来源）、架构师五合集第一批 20 篇（`architecture-practice` 专题）；待分析的 199 篇为架构师 5 个历史合集其余文章（2015-08-09 至 2026-01-02，微信原文，见 [`docs/jiagoux-albums-archive.md`](docs/jiagoux-albums-archive.md)）。来源类型支持 `wechat`/`official`/`mirror`，详见 [`docs/initialization-coverage.md`](docs/initialization-coverage.md)。后续新增由 `ingest` 自动归集并更新账本与汇总。清单不代表官方认证信息，`微信号` 标为“待核实”的请按实际情况调整。

## 快速开始

要求 Python 3.11+（开发环境 3.13，脚本仅依赖标准库与 PyYAML）。

```bash
pip install -r requirements.txt
python scripts/repo.py validate
python -m unittest discover -s tests -v
```

### 1. 登记/调整公众号

直接编辑 [`accounts.md`](accounts.md) 的表格，或：

```bash
python scripts/repo.py add-account --slug tencent-tech --name "腾讯技术工程" \
  --focus "后台架构、AI 工程化、研发效能" --cadence weekly
```

### 2. 放入原文并归档

按 [`templates/raw-article.md`](templates/raw-article.md) 写 `inbox/<account>/<文件名>.md`：

```bash
python scripts/repo.py ingest inbox/jiqizhixin/2026-12-15-roi.md
```

此时原文按规范重命名归档到 `accounts/jiqizhixin/articles/2026-12/`，账号索引显示“待分析”。

### 3. 产出分析并入库

人或 LLM 按 [`prompts/analyze-article.md`](prompts/analyze-article.md)，参照 [`templates/analysis.md`](templates/analysis.md) 写出 `inbox/jiqizhixin/2026-12-15-roi.analysis.md`，然后：

```bash
python scripts/repo.py ingest inbox/jiqizhixin/2026-12-15-roi.md \
  --analysis inbox/jiqizhixin/2026-12-15-roi.analysis.md --cleanup
```

一条命令自动完成：原文归档（或确认已归档）→ 专题归属检查/新建 → 分析文件落位 → 账本更新 → 专题 `README.md`、`analysis/README.md`、账号 `INDEX.md` 重建 → 可选清理 inbox 暂存。最后运行：

```bash
python scripts/repo.py validate
```

详细步骤、失败语义与命令输出见 [`docs/workflow.md`](docs/workflow.md)。

## 新文章入库后的处理逻辑

```text
inbox 原文
  │  ingest：校验 → URL 规范化 → 去重 → 规范命名 → 写归档 → 重建账号索引
  ▼
accounts/<slug>/articles/YYYY-MM/YYYY-MM-DD-<title-slug>-<hash8>.md
  │  人/LLM 按 prompt 分析：专题判定 + 结构化 claims（new/supports/duplicate/supersedes/conflicts）
  ▼
inbox 分析文件
  │  ingest --analysis：前置校验 → 账本状态转移（内存中）→ 写盘 → rebuild
  ▼
analysis/topics/<topic>/analyses/YYYY-MM/<file>.md
claims.yaml  →  自动生成 README.md（专题学习汇总） / analysis/README.md / accounts/<slug>/INDEX.md
```

### 专题判定

- 先对照 `taxonomy/topics.yaml` 的 `description`、`aliases` 与专题 `README.md`：主论点属于现有专题边界就归入现有 slug。
- 现有专题都不覆盖时，分析文件填写新 `slug`、`topic_title`、`topic_description`（可选 `topic_aliases` / `topic_keywords`）；`ingest` 自动登记注册表、创建专题目录、空账本与汇总。
- 新专题的标题/别名与已有专题冲突、或把已有专题别名当 slug，都会被拒绝；自动任务新建专题时会在提交摘要/任务报告中标注，供人工复核边界。

### 结论关系与汇总更新

| 关系 | 语义 | 对汇总的影响 |
| --- | --- | --- |
| `new` | 全新观点/结论/事实/数据/实践 | 分配 `C-xxx`，进入“核心观点与关键结论”或“重要事实与数据” |
| `supports` | 为已有结论补充证据/样本 | 不新增 ID；来源单元格追加“·佐证” |
| `duplicate` | 与已有结论重复（转载、复述） | 不新增 ID、不重复展示；来源以 `duplicate` 记录在账本 |
| `supersedes` | 新证据使旧结论过时或被更准确结论取代 | 新结论进入有效区；旧结论移入“已过时 / 被替代”，显示替代链与依据 |
| `conflicts` | 与旧结论矛盾但尚未定论 | 双方移出有效区，进入“争议与冲突”，列出双方来源与分歧点 |

- 冲突后续被替代：被替代方进入“已过时 / 被替代”；若只替代一方，另一方自动恢复有效并记录 `reopened`。
- 过时、重复、冲突都**不做静默物理删除**：从当前有效结论中移除，同时在账本 `history`、分析清单与“已过时 / 被替代”中保留追溯。日常流程不删原文与分析；撤稿/版权类删除由维护者按 [`docs/workflow.md`](docs/workflow.md) 第 10 节人工处理。
- 每条有效结论的来源列标注 `公众号名称 发布日期` 并链接到原文归档；专题汇总内还有全部文章的“发布日期 / 公众号 / 原文 / 分析 / 账本变化”清单。
- 想看填充后的真实版式，可查看 [`docs/example-topic-summary.md`](docs/example-topic-summary.md)（**合成数据**，由当前版本脚本实际生成，非真实文章）。

### 去重与转载

- 同一规范化 URL 重复入库：校验正文与元数据一致后返回“已归档”，不重写文件。
- 同一 URL 正文变化：拒绝，保护原文不可变。
- 不同账号转载同一正文：原文 front matter 必须写 `repost_of: <article_uid>`；分析中相关结论应使用 `duplicate` 合并到已有结论，而不是重复 `new`。

## 命名规则速查

| 对象 | 规则 | 示例 |
| --- | --- | --- |
| 公众号 / 专题 slug | `^[a-z0-9]+(-[a-z0-9]+)*$` | `jiqizhixin`、`ai-coding` |
| 原文 | `accounts/<slug>/articles/YYYY-MM/YYYY-MM-DD-<title-slug>-<hash8>.md` | `accounts/jiqizhixin/articles/2026-12/2026-12-15-ai-coding-的-roi-怎么算-1a2b3c4d.md` |
| 分析 | `analysis/topics/<topic>/analyses/YYYY-MM/YYYY-MM-DD-<slug>-<title-slug>-<hash8>.md` | `analysis/topics/ai-coding/analyses/2026-12/2026-12-15-jiqizhixin-ai-coding-的-roi-怎么算-1a2b3c4d.md` |
| 专题汇总 / 账本 | `analysis/topics/<topic>/README.md`、`claims.yaml` | `analysis/topics/ai-coding/README.md` |
| 结论编号 | `C-001` 起，专题内递增，永不复用 | `C-001`、`C-002` |

- 文件名中的日期为**发布日期**，年月目录按 `Asia/Shanghai` 时区计算；`hash8` 为规范化 URL 的 SHA-256 前 8 位。
- 标题清洗：NFKC → 小写 → 非字母数字/汉字折叠为 `-` → 最长 48 字符 → 空则 `untitled`；完整原标题保存在 front matter。
- 无时区 datetime 会被拒绝；仅写日期按当日 `00:00:00 +08:00` 处理。完整规则见 [`docs/naming.md`](docs/naming.md)。

## WorkBuddy 每日自动任务

**GitHub 只用于存放规则与产物，不配置 Actions/CI。** 任务说明、提示词、账号清单、专题注册表与账本都在 Git 中；每天 09:00 由 WorkBuddy 自动任务拉取最新 `main` 并执行：

```bash
bash scripts/cloud_sync.sh                 # 强制：干净工作区 + main 快进到 origin/main，失败即终止
python3 scripts/repo.py validate            # 预检（另跑单元测试）
# ……按账号建议频率采集最近 7 天未归档文章 → inbox → ingest → 分析 → ingest --analysis……
# validate + 测试通过后，以仓库作者 magicRefeng 身份提交并 git push origin main
```

- 采集规则：只取最近 7 天、全文可获取、未归档的文章；每账号最多 2 篇、单次最多 6 篇；仅有摘要或网页打不开就跳过，绝不编造。
- 巡检节奏：`daily` 每天；`每周 3–5 次` 在周一/三/五；`weekly` 在周一；其他值跳过并提示补全。
- 完整执行契约、自包含提示词、提交/推送与失败处理、密钥说明见 [`docs/workbuddy-automation.md`](docs/workbuddy-automation.md)。
- 凭据只在 WorkBuddy 运行环境/系统凭据存储中；`.env.example` 只列变量名，真实 `.env` 已被忽略；不把 Token 放进 clone URL、git remote 或日志。
- 分析内容不通过 `sed/awk` 自动改写 `AGENTS.md`/规则文档，只经 `ingest` 更新结构化账本与生成文件。

## 校验与测试

- `python scripts/repo.py validate`：检查命名与布局、front matter 推导一致性、正文哈希、URL/UID 唯一性、`repost_of`、专题目录布局、分析路径、claims 结构、账本状态/替代链/对称冲突/来源、changelog 与分析一一对应、生成文件是否最新。
- WorkBuddy 自动任务在提交前执行 `validate` 与全部单元测试；本地执行相同命令即可复核。
- 分析入库会占用递增的结论编号并依赖当前账本，**同一时间只允许一个写账本的任务**；若 `origin/main` 在任务期间前进，rebase 后需重新运行 `ingest` 与校验，不能手工合并生成文件。

## 自动化边界

| 由脚本确定性完成 | 由人或 LLM 完成 |
| --- | --- |
| 命名、归档、URL/正文去重、专题注册与别名冲突检查、账本状态转移、汇总/索引生成、校验与测试 | 阅读原文、提炼观点、判断专题归属、选择结论关系与目标编号、撰写证据与分析正文 |

仓库不绑定具体模型 API 或采集器：WorkBuddy 每日自动任务或人工按 [`prompts/analyze-article.md`](prompts/analyze-article.md) 产出分析文件，再走同一套 `ingest` 与校验。`AGENTS.md` 提供了 Agent 操作本仓库时的约束入口。

## 数据与版权

- 原文归档用于内部学习与研究，保留完整来源链接；公开托管前请评估版权风险，不建议将仓库做成公开的全文转载站。
- 图片默认保留远程链接，不把大图二进制提交进 Git；微信图片可能有防盗链，溯源以 `source_url` 与归档正文为准。
- 初始 `accounts.md` 与 `taxonomy/topics.yaml` 是起点配置，不是官方认证信息；请按团队关注范围调整。
- 来源链接默认使用 `mp.weixin.qq.com` 原文；无法取得原文时可使用官方技术站或镜像页，并在 front matter 设置 `source_kind: official` 或 `mirror`，汇总与索引会明确标注来源类型。
