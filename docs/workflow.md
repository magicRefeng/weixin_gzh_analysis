# 新文章入库与维护流程

本文件描述一篇文章从“进入 inbox”到“校验通过后随产物提交推送”的完整处理逻辑，以及过时、重复、冲突信息的更新规则。每日自动执行由 WorkBuddy 自动任务负责（见 [workbuddy-automation.md](workbuddy-automation.md)）；GitHub 仅用于存放规则与产物。命名细节见 [naming.md](naming.md)，结构原因见 [architecture.md](architecture.md)。

## 1. 角色分工

| 角色 | 负责 | 不负责 |
| --- | --- | --- |
| WorkBuddy 自动任务 / 人工 | 同步最新仓库，采集/放入新文章到 `inbox/<account>/`，按步骤执行 | 不改归档原文、不手改账本 |
| 分析人 / LLM Agent | 阅读原文，按 `prompts/analyze-article.md` 生成分析文件到 `inbox/` | 不手改 `README.md`、`INDEX.md`、`claims.yaml` |
| `scripts/repo.py ingest` | 校验、归档、去重、账本状态转移、重建汇总与索引 | 不做语义判断、不抓取文章 |
| WorkBuddy 自动任务 | 启动同步、预检、执行步骤、`validate` + 单元测试、以仓库作者身份提交并推送 `main` | 不绕过校验，不把密钥写入仓库 |
| 维护者 | 复核新专题、冲突、替代关系与来源真实性；手工修订/回滚 | 不绕过校验手改生成文件 |

采集与处理是解耦的：公众号文章列表没有稳定公开的官方 API，采集端可采用任意 RSS 网关、浏览器插件或人工导出，只要最终产出 `inbox/` 下的 Markdown 即可；仓库本身不绑定采集实现。

## 2. 端到端流程

```mermaid
flowchart LR
    A["WorkBuddy 自动任务<br/>同步 main → inbox"] --> B["repo.py ingest 原文<br/>归档 + 账号索引"]
    B --> C["人或 LLM 按 prompt 分析<br/>写入 inbox 分析文件"]
    C --> D["repo.py ingest --analysis<br/>校验 + 账本 + 专题汇总"]
    D --> E["repo.py validate + 测试"]
    E --> F["作者身份提交产物<br/>推送 main（GitHub 仅存储）"]
```

也可以一步完成原文归档与分析入库（第 5 节命令），两种方式最终结果相同。

## 3. 第 0 步：登记公众号

公众号注册表是 `accounts.md`。新增账号：

```bash
python scripts/repo.py add-account \
  --slug tencent-tech \
  --name "腾讯技术工程" \
  --wechat-id "待核实" \
  --focus "后台架构、AI 工程化、研发效能" \
  --cadence weekly
```

等价于在 `accounts.md` 的 `<!-- ACCOUNTS:START/END -->` 之间追加一行并运行 `rebuild`。规则：

- `slug` 唯一且只含小写字母、数字、单个连字符；
- 名称唯一；状态只能是 `active` / `paused` / `archived`；只有 `active` 账号能入库新文章；
- 不要手工在 `accounts/` 下建目录，`rebuild` 会为每个账号生成 `accounts/<slug>/INDEX.md`。

## 4. 第 1 步：把原文放进 inbox

目录：`inbox/<account-slug>/<任意文件名>.md`。从 `templates/raw-article.md` 复制。最小 front matter：

```yaml
---
schema_version: 1
account: jiqizhixin
title: "文章原始标题"
source_url: "https://mp.weixin.qq.com/s/xxxx"
# wechat（默认，公众号原文）| official（官方技术站）| mirror（镜像/转载）
source_kind: wechat
published_at: "2026-12-15T08:30:00+08:00"
collected_at: "2026-12-15T18:00:00+08:00"   # 可选；缺省等于 archived_at
author: "作者"                              # 可选
digest: "摘要"                              # 可选
repost_of: null                             # 转载时填原文的 article_uid
---
正文 Markdown……
```

注意事项：

- 正文保留原文的小标题、列表、关键数据、图片链接；不要混入分析评论。
- 优先使用公众号原文；无法取得原文时可使用官方技术站/镜像页并显式设置 `source_kind: official` 或 `mirror`，不得把镜像链接标成 `wechat`。
- 图片默认保留原链接（Markdown 语法），不要把大图二进制提交进 Git；如需长期保存截图，放到外部对象存储并在正文引用稳定链接。微信图片可能存在防盗链，**原文链接始终是最终溯源依据**。
- 这里没有照搬公众号文章，只是收集用于内部学习研究的文本与来源；不要将仓库公开为“全文转载站”，版权/撤稿处理见第 10 节。

## 5. 第 2 步：归档原文

```bash
# 仅归档原文：先占位，稍后再分析
python scripts/repo.py ingest inbox/jiqizhixin/2026-12-15-roi.md
```

`ingest` 对原文执行以下处理（全部通过后才写盘）：

1. 解析 front matter 与正文；`schema_version` 必须为 1；`account` 必须存在于 `accounts.md` 且状态为 `active`（已归档文章补做分析时不受 `paused` 限制）。
2. 校验 `title`、`published_at`；时间按 `Asia/Shanghai` 规范化（仅日期按当日 00:00 处理，无时区 datetime 报错）。
3. 解析 `source_kind`（缺省 `wechat`）；规范化 `source_url`（`https`、去 fragment、去跟踪参数、查询参数排序、去尾斜杠），`wechat` 校验 `mp.weixin.qq.com` 与 `/s` 路径，`official`/`mirror` 校验为公网 https 文章链接。
4. 计算 `short_hash`（规范化 URL 的 SHA-256 前 8 位）、`article_uid`、`content_hash`（正文 SHA-256）与规范归档路径。
5. 去重：
   - 同一规范化 URL 已归档：校验正文哈希与公众号/标题/发布时间完全一致后，按“已归档，校验通过”返回，**不重写、不更新 `archived_at`**；正文变化或元数据不一致则报错。
   - URL 不同但正文哈希与已有文章相同：视为转载，必须在原文 front matter 设置 `repost_of: <已有 article_uid>`，否则拒绝。
   - `repost_of` 必须指向仓库中已存在的文章。
6. 写归档原文（按规范 front matter + 正文），重建账号索引；账号索引中该文显示为“待分析”。
7. 若带 `--cleanup`，删除位于 `inbox/` 内的暂存原文（不会删除 `inbox/` 之外的文件）。仅归档原文时通常先不加 `--cleanup`，以便下一步分析；也可以清理后直接从归档路径读取原文。

## 6. 第 3 步：生成分析文件

人或 LLM 使用 `prompts/analyze-article.md`，读取：

- 原文（归档路径或 inbox 原文）；
- `taxonomy/topics.yaml`（现有专题、边界、别名）；
- 目标专题的 `README.md` 与 `claims.yaml`（当前结论、编号、状态）。

产出 `inbox/<account-slug>/<文件名>.analysis.md`（模板见 `templates/analysis.md`）。核心处理逻辑：

### 6.1 专题归属

1. **优先归入已有专题**：文章的主论点与核心结论落在某专题的 `description` / `aliases` 边界内，就填该专题的 `slug` 和注册表中的 `title`。
2. 仅仅出现相同关键词、但主论点属于另一领域时，不归入该专题。
3. **确属新主题才新建**：`topic` 填新的合法 slug；必须提供 `topic_title`（≤ 60 字符）与 `topic_description`（≥ 6 字符，明确边界）；可选 `topic_aliases`、`topic_keywords`。
4. 不允许把已有专题的标题或别名当作 `topic` 填；`ingest` 会提示应使用的 slug。新专题标题/别名与已有专题冲突时会被拒绝。
5. 新专题由 `ingest` 自动登记到 `taxonomy/topics.yaml`、创建目录与空账本；自动任务在提交摘要/任务报告中标注新专题供人工复核边界。如果只是现有专题的新叫法，应改为已有 slug，并把新叫法补进该专题的 `aliases`。

### 6.2 结构化结论（claims）与关系

每篇分析至少 1 条结构化结论。`kind` 取 `viewpoint` / `conclusion` / `fact` / `data` / `practice`；`statement` 必须脱离上下文可读；`evidence` 必须写明原文依据；`scope` 写适用条件；`confidence` 取 `high` / `medium` / `low`。`relation` 与 `targets` 的语义如下（`targets` 必须是当前账本中已存在的 `C-xxx` 编号）：

| relation | 何时使用 | 账本动作 | 汇总变化 |
| --- | --- | --- | --- |
| `new` | 提出了账本中不存在的独立观点/结论/数据/事实/实践 | 新建 `C-xxx`，来源为 `origin`，状态 `active` | 进入第 1 或第 2 节的有效表格 |
| `supports` | 与已有结论方向一致，且补充了新的证据、样本或案例 | 不新建 ID；给目标增加 `support` 来源与 `supported` 历史 | 目标仍在有效表格，来源单元格加“·佐证” |
| `duplicate` | 与已有结论实质相同且没有新增证据（如转载、复述、引用同一组数据） | 不新建 ID；给目标增加 `duplicate` 来源与 `duplicate` 历史 | 不重复展示结论；重复来源记录在账本与分析清单中 |
| `supersedes` | 新文章提供了更新/更强证据，旧结论过时、错误或需要被更准确的新结论取代 | 新建新 ID；旧结论 `superseded_by=新ID`，从有效区移出；清理旧结论的冲突边；若旧结论是某冲突一方，另一方在不再冲突时自动 `reopened` | 新结论进入有效区；旧结论进入第 4 节“已过时 / 被替代”，可显示替代链 |
| `conflicts` | 与已有结论相互矛盾，且本文不能单方面证明旧结论失效（口径不同、样本不同、证据不足） | 新建新 ID；双方 `conflicts_with` 互指，状态均变为 `disputed`，均不计入有效条目 | 双方从有效区移出，进入第 3 节“争议与冲突”，展示双方来源与分歧点 |

补充规则：

- `targets` 不能指向已被替代的编号；需要引用当前有效结论，而不是旧版本。若不确定新结论是 `new` 还是 `supports`，优先 `new` 并把 `scope` 写窄；若不确定是 `supersedes` 还是 `conflicts`，优先 `conflicts`（不静默覆盖旧结论，交给后续证据或人工裁决）。
- 同一篇文章可以用多条 claim 表达不同关系（例如一条 `supersedes`、一条 `supports`）。
- `key`（`c1`、`c2`）只在本次分析内部有效；`ingest` 生成的 `claim_effects` 记录它映射到哪个 `C-xxx` 或目标。
- 所有结论、数据必须来自原文；不得编造数字、引文或来源。原文没有的信息写入“局限、争议与待验证”，而不是 claims。

### 6.3 分析正文

至少包含：文章速览、核心观点与论证、关键结论/数据与事实、对团队/业务的启示、局限/争议/待验证、关联阅读。正文是给人看的展开分析；front matter 中的 claims 是给账本与汇总使用的结构化输入，两者应一致。

## 7. 第 4 步：分析入库

```bash
# 方式 A：原文还在 inbox（或已归档，路径可重复传）
python scripts/repo.py ingest \
  inbox/jiqizhixin/2026-12-15-roi.md \
  --analysis inbox/jiqizhixin/2026-12-15-roi.analysis.md \
  --cleanup

# 方式 B：原文已归档，直接传归档路径
python scripts/repo.py ingest \
  "accounts/jiqizhixin/articles/2026-12/2026-12-15-ai-coding-的-roi-怎么算-1a2b3c4d.md" \
  --analysis inbox/jiqizhixin/2026-12-15-roi.analysis.md \
  --cleanup
```

处理顺序（前 6 项全部在内存完成，任一失败都不会写任何文件）：

1. 原文处理同第 2 步：新则归档，已归档则校验一致性。
2. 解析分析文件：`schema_version`、摘要 `summary`、`key_points`、`open_questions`、`analyzed_at`、`claims` 结构；分析正文不能为空。
3. 检查同一 `article_uid` 是否已有分析文件；有则拒绝，禁止重复分析或覆盖。
4. 解析专题：已有专题校验标题与元信息一致；新专题做 slug/标题/别名冲突检查并准备登记。
5. 在账本副本上应用 claims（第 6.2 节的关系语义）；失败则丢弃副本。
6. 组装最终分析文件 front matter（由脚本写入 `article_uid`、`account`、`article_title`、`published_at`、`source_url`、`article_path`、`topic_title`、`ingested_at`、`claim_effects` 等规范字段）。
7. 依次写盘：新专题写 `taxonomy/topics.yaml`；新原文写归档；写分析文件到 `analysis/topics/<topic>/analyses/YYYY-MM/`；写 `claims.yaml`；调用 `rebuild` 重建：
   - 目标专题 `README.md`
   - `analysis/README.md` 总览
   - 相关账号 `INDEX.md`（全部账号索引重建，内容不变的不写）
8. 全部成功后，若带 `--cleanup`，删除位于 `inbox/` 内的原文与分析暂存文件（空目录一并清理，但不会删除 `inbox/` 本身）。
9. 输出本次变化：新专题、账本变化（如“替代 C-001 → C-003；与 C-002 冲突，新结论记为 C-004”）。

如果进程在第 7 步因磁盘等 IO 异常中断，仓库可能处于半写状态：用 `git status` 检查并用 `git checkout -- .` / 删除新增文件回滚工作区，然后重试。正常校验失败与关系错误都发生在写盘之前。

## 8. 汇总文件如何自动更新

每个专题的 `README.md` 由 `claims.yaml` 与专题内分析文件确定性生成，结构固定：

| 汇总章节 | 内容 | 数据来源 |
| --- | --- | --- |
| 头部 | 最后更新时间、文章数、公众号数、有效条目、已替代数、争议组数 | 账本 + 分析清单 |
| 1. 核心观点与关键结论 | 当前 `active` 的 `viewpoint` / `conclusion` / `practice`，每条带 ID、类型、置信度、适用范围、来源 | 账本 claims |
| 2. 重要事实与数据 | 当前 `active` 的 `fact` / `data` | 账本 claims |
| 3. 争议与冲突（未决） | 每对冲突一个 `CF-xx` 区块，列出双方结论、各自来源与分歧点 | 账本冲突边与 `disputed` 历史 |
| 4. 已过时 / 被替代 | 被替代结论、当前替代结论（支持多级替代链）、原来源、依据与时间 | 账本 `superseded_by` 与 `superseded` 历史 |
| 5. 专题文章分析清单 | 专题内全部文章：发布日期、公众号、原文链接、分析链接、本次账本变化 | 分析文件 front matter |
| 6. 维护记录 | 最近 12 次入库时间、文章与变化；完整记录在 `claims.yaml` | 账本 `changelog` |

来源标注规则：有效表格的“来源”单元格显示 `[公众号名称 发布日期](原文相对链接)`；`supports` 来源追加 `·佐证`；`duplicate` 来源不进入有效表格的来源列，但保留在账本 `sources` 与分析清单的“账本变化”中。每个条目都能沿原文链接回到归档文本，沿分析清单回到分析文件。

`analysis/README.md` 提供跨专题导航（分析数、有效条目、争议组、已替代数、最近更新）；`accounts/<slug>/INDEX.md` 提供账号视角的全部文章、所属专题、分析链接与“已分析 / 待分析”状态。

## 9. 过时、重复、冲突信息的处理规则

| 情形 | 识别与关系 | 汇总中的处理 | 是否物理删除 | 追溯方式 |
| --- | --- | --- | --- | --- |
| 新观点/结论/数据/事实 | `new` | 加入有效表格 | 否 | 结论 `history.created` |
| 新文章佐证旧结论 | `supports` | 结论保留，来源加“·佐证” | 否 | `sources.role=support`、`history.supported` |
| 转载或复述旧结论 | `duplicate` | 不产生重复行；只在分析清单标“重复并入 C-xxx” | 否 | `sources.role=duplicate`、`history.duplicate` |
| 旧结论过时/被更准确结论取代 | `supersedes` | 旧结论从第 1/2 节移出，写入第 4 节并显示替代链；新结论进入有效区 | 否（从“当前结论”中移除即逻辑删除） | 旧结论 `superseded_by`、新结论 `supersedes`、`history.superseded` |
| 新旧结论矛盾但未定论 | `conflicts` | 双方从有效区移出，进入第 3 节；有效条目数减少、争议组数增加 | 否 | 双向 `conflicts_with`、双方 `history.disputed` 与分歧点 |
| 冲突被后续文章解决 | 新结论 `supersedes` 冲突一方或双方 | 被替代方进入第 4 节；若只替代一方，另一方不再有冲突边则自动恢复 `active` 并记录 `reopened`；双方都被替代则新结论生效 | 否 | `reopened` 历史 + 替代链 |
| 原结论仅因措辞不严谨需修订 | 新文章给出更准确表述 | 使用 `supersedes` 写出新表述，并在 `note` 说明原因；不要直接改旧 claim 文本 | 否 | 替代链 |
| 文章撤稿、侵权投诉或误入库 | 不在日常 ingest 流程 | 维护者执行仓库级修订并在提交说明/任务报告说明；见第 10 节 | 仅此时允许删除文件 | Git 历史与提交记录 |

**“删除”策略**：日常工作流不做静默物理删除。所谓“从汇总删除”实际是：

1. `superseded` 条目不进入第 1/2 节当前结论，只保留在第 4 节与账本中；
2. `disputed` 条目不进入有效表格，只保留在第 3 节；
3. `duplicate` 不新增条目，不重复展示；
4. 任何变化都有 `history`、`changelog` 和 Git 提交记录，避免“结论被谁、依据哪篇文章改掉”无法回答。

## 10. 修订、回滚与边界情况

- **回滚一次入库**：优先 `git revert <commit>`，不要手工删账本行。若后续提交已引用被回滚的结论，revert 后 `validate` 会报错，需要按顺序重新入库后续分析或人工修复。
- **文章需要修订（同一 URL 正文更新、标题变化）**：`ingest` 拒绝覆盖已归档原文。请新建一次“修订分析”或联系维护者走专门修订提交；不要直接改归档文件或文件名。
- **误入库/测试数据**：尚未推送的本地提交可丢弃；已推送的用 `git revert <commit>` 并由维护者重建/校验。
- **版权投诉/撤稿**：维护者删除对应原文与分析文件、更新/重建汇总，并在提交说明/任务报告中列明受影响的 `C-xxx`；建议同时补一条更正性结论（通过后续文章/更正说明）或手工修订账本。该类操作需要人工复核，`ingest` 不自动处理。
- **专题更名**：不建议。确需更名时由维护者一次性修改 `taxonomy/topics.yaml` 的 slug、移动目录、修改分析 front matter 的 `topic`、账本 `topic`，并运行 `validate` 与全量重建。
- **并发入库**：分析入库会分配递增的结论编号，并依赖当前账本状态，因此**同一时间只允许一个写账本的任务**（WorkBuddy 自动任务单实例运行）。若一个任务运行期间 `origin/main` 被其他提交推进：推送前检查失败，需 rebase 后重新运行 `ingest`/`rebuild`/校验；若 `targets` 因编号或替代链变化而失效，按新账本更新分析文件；无法安全重跑则中止报告，禁止强推。

## 11. 校验与自动任务

本地验证（WorkBuddy 自动任务在提交前也会执行）：

```bash
python scripts/repo.py validate
python -m unittest discover -s tests -v
```

`validate` 检查：

- `accounts.md` 表格、账号目录布局、原文路径/文件名/front matter/content_hash 一致性、URL 与 UID 唯一性、`repost_of` 有效性；
- 专题注册表唯一性；专题目录只允许 `README.md`、`claims.yaml`、`analyses/YYYY-MM/*.md`；`analysis/` 根目录不放同级专题汇总；
- 分析文件路径、front matter 与原文/专题一致性、claims 结构、`claim_effects` 完整性，以及分析文件内容与账本 `changelog.analysis_hash` 的一致性（防止静默修改分析档案）；
- 账本状态与关系（对称冲突、替代链、来源、结论文本与原分析一致、`next_claim_number`、changelog 与分析一一对应）；
- 生成文件 `README.md` / `INDEX.md` 是否与当前状态一致。

仓库**不使用 GitHub Actions**；每日任务由 WorkBuddy 自动任务执行，流程与提交/推送规则见 [`workbuddy-automation.md`](workbuddy-automation.md)。自动任务报告及人工复核/PR 检查清单：

- [ ] 原文来源链接、发布日期、公众号真实准确；正文是文章原文而非拼接稿；只采集全文可获取的文章。
- [ ] `summary`、claims 与原文一致，无编造数据；证据字段具体可核验。
- [ ] 专题归属合理；新专题已检查别名冲突，边界清晰且不是一次性产品名。
- [ ] `supports` / `duplicate` / `supersedes` / `conflicts` 使用正确；特别是没有把“有争议”误写成 `supersedes` 静默覆盖。
- [ ] `python scripts/repo.py validate` 与单元测试通过，未手工修改自动生成文件。
- [ ] 新专题、冲突与替代关系已在提交摘要/任务报告中显式说明，供人工复核。

## 12. 当前边界（v1）

- 语义分析不内置模型调用：`ingest` 只接收结构化分析文件；如果不使用 LLM，由人工完成同一模板即可。
- 汇总中每个结论只展示其 `statement` 与来源；完整证据、全部历史在 `claims.yaml` 与对应分析文件中。
- 无替代撤回（retract）关系：目前只有 `supersedes`（有替代结论的过时）与 `conflicts`（未决冲突），撤稿类场景按第 10 节人工处理。
- 账本使用 YAML 保存在 Git 中，适合数百到数千条结论、单仓库协作；更大的规模应考虑把账本迁移到数据库，同时保留本仓库的归档与生成规范。
