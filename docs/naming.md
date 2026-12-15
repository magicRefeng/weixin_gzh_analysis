# 命名规则

本文件是命名约定的规范说明；`scripts/repo.py validate` 会按同样规则检查仓库。所有 slug、路径、时间都遵循下列约定。

## 1. 总则

- 文件统一使用 UTF-8 编码、LF 换行；Markdown 链接使用 `/` 分隔的相对路径。
- 公众号 slug、专题 slug 只使用小写 ASCII 字母、数字和单个连字符，确保跨平台、URL 友好、无需转义。
- 文件名中可以保留中文，因为标题需要可读性；标题先清洗再拼入文件名，**完整原标题永远保存在 front matter 的 `title` 中**。
- 归档路径一经生成不再改名。`validate` 会由 front matter 重新推导规范路径并与之比对。

## 2. 时间与目录

| 项目 | 规则 |
| --- | --- |
| 时区 | 一律以 `Asia/Shanghai` 为准 |
| `published_at` | 推荐 `2026-12-15T08:30:00+08:00`（带时区偏移的 ISO 8601，也接受 `Z`）；仅写 `YYYY-MM-DD` 时按当日 `00:00:00 +08:00` 处理 |
| 不带时区的 datetime | 拒绝，例如 `2026-12-15T08:30:00` 会报错，避免把发布时间猜错 |
| 规范化存储 | `YYYY-MM-DDTHH:MM:SS+08:00`（秒级） |
| 归档年月目录 | 取 `published_at` 在 `Asia/Shanghai` 下的 `YYYY-MM`，即 `articles/YYYY-MM/`、`analyses/YYYY-MM/` |
| `collected_at` | 可选；未提供时等于 `archived_at` |
| `archived_at` | 首次入库时间，由 `ingest` 生成；重复入库不会改变 |
| `analyzed_at` | 分析 front matter 可提供；未提供时等于本次入库时间 |
| `ingested_at` | 分析入库时间，由 `ingest` 生成 |

**跨月示例**：`published_at = 2026-11-30T23:30:00-05:00`（纽约时间）对应上海时间 `2026-12-01T12:30:00+08:00`，应归入 `2026-12/`，文件名日期为 `2026-12-01`。

## 3. 文章链接与哈希

`source_url` 默认指向微信公众号文章，域名为 `mp.weixin.qq.com`，路径以 `/s` 开头；此时 `source_kind` 可省略（默认 `wechat`）。如果无法取得微信原文，可改用公开、可复核的官方技术站或镜像转载页，并在原文 front matter 显式标注 `source_kind`：

| `source_kind` | 含义 | `source_url` 要求 |
| --- | --- | --- |
| `wechat`（默认） | 微信公众号原文 | 域名 `mp.weixin.qq.com`，路径以 `/s` 开头 |
| `official` | 官方技术博客/社区 | 公网 https 链接，不能是本地/内网地址 |
| `mirror` | 第三方镜像或转载页 | 公网 https 链接，不能是本地/内网地址；分析和汇总中会标注“镜像” |

来源类型写入归档原文、分析文件（非 `wechat` 时）与账本来源；综合分析清单与账号索引会显示“微信/官网/镜像”列。不得用镜像链接冒充公众号原文，同一篇文章的不同来源 URL 视为不同 `source_url`。链接规范化规则如下：

1. 协议统一为 `https`，域名转小写；
2. 去掉 `#fragment`；
3. 去掉跟踪参数（`scene`、`subscene`、`chksm`、`from`、`isappinstalled`、`mpshare`、`share_*`、`exportkey`、`pass_ticket`、`wx_header`、`sharer_share*`、`clicktime`、`enterid`、`ascene`、`devicetype`、`version`、`nettype`、`lang`、`fontScale`、`poc_token`、`appmsg_token` 等）；
4. 剩余查询参数按键、值排序后重新编码；
5. 去掉多余斜杠和末尾斜杠（根路径 `/` 除外）。

由规范化 URL 计算两个值：

- `short_hash`：`SHA-256(normalized_url)` 的十六进制前 **8 位**，出现在文件名与 `article_uid` 中；
- `content_hash`：`sha256:` + `SHA-256(normalized_body)` 的 64 位十六进制，用于发现正文篡改与跨账号转载。

`normalized_body` 的处理：CRLF/CR 统一为 LF，去掉首尾空白，末尾保留一个换行。正文任何实际内容变化都会改变 `content_hash`。

`article_uid` 格式：`<account-slug>:<YYYY-MM-DD>:<short_hash>`，例如 `jiqizhixin:2026-12-15:1a2b3c4d`。它用于：

- 转载文章在原文 front matter 中写 `repost_of: <article_uid>`；
- 分析、账本来源、变更日志引用文章。

两个约束：同一 `source_url` 只能归档一次；不同 URL 但正文哈希相同的文章，必须显式设置 `repost_of` 才能归档。

## 4. 标题清洗（title slug）

用于生成文件名的标题片段按以下步骤产生（与原始标题分开保存）：

1. Unicode NFKC 规范化，去首尾空白，ASCII 字母转小写；
2. 把非字母、非数字、非汉字字符（标点、空白、斜杠、引号、emoji 等）折叠为单个 `-`；
3. 去掉首尾 `-`，连续 `-` 合并为一个；
4. 最长 **48 个字符**（截断后再次去掉末尾 `-`）；
5. 若结果为空，回退为 `untitled`。

示例：

| 原始标题 | title slug |
| --- | --- |
| `AI Coding 的 ROI 怎么算？` | `ai-coding-的-roi-怎么算` |
| `Claude Code 在企业级研发中的 10 个坑` | `claude-code-在企业级研发中的-10-个坑` |
| `A/B 测试：到底有没有用？` | `a-b-测试-到底有没有用` |
| `？？？` | `untitled` |

标题清洗后最多 48 个字符，加上日期、账号、哈希与扩展名，最长的分析文件名也低于常见文件系统 255 字节限制。清洗后的文件名不含空格、`#`、`%`、引号、括号等对 URL 与 Markdown 链接不友好的字符。

完整原始标题必须保留在原文 front matter 的 `title` 中；标题修订不会重命名归档文件（见 [workflow.md](workflow.md) 的修订流程）。

## 5. 路径与文件名

| 对象 | 规则 | 示例 |
| --- | --- | --- |
| 公众号 slug | `^[a-z0-9]+(?:-[a-z0-9]+)*$`，注册表内唯一 | `jiqizhixin`、`tencenttech` |
| 专题 slug | 同上；全局唯一；与任何已有专题标题/别名规范化后不冲突 | `ai-coding`、`rag-evaluation` |
| 公众号目录 | `accounts/<account-slug>/` | `accounts/jiqizhixin/` |
| 账号索引 | `accounts/<account-slug>/INDEX.md`（自动生成） | `accounts/jiqizhixin/INDEX.md` |
| 原文归档 | `accounts/<account-slug>/articles/<YYYY-MM>/<YYYY-MM-DD>-<title-slug>-<short_hash>.md` | `accounts/jiqizhixin/articles/2026-12/2026-12-15-ai-coding-的-roi-怎么算-1a2b3c4d.md` |
| 分析文件 | `analysis/topics/<topic-slug>/analyses/<YYYY-MM>/<YYYY-MM-DD>-<account-slug>-<title-slug>-<short_hash>.md` | `analysis/topics/ai-coding/analyses/2026-12/2026-12-15-jiqizhixin-ai-coding-的-roi-怎么算-1a2b3c4d.md` |
| 专题汇总 | `analysis/topics/<topic-slug>/README.md`（自动生成） | `analysis/topics/ai-coding/README.md` |
| 专题账本 | `analysis/topics/<topic-slug>/claims.yaml`（自动维护） | `analysis/topics/ai-coding/claims.yaml` |
| 全局总览 | `analysis/README.md`（自动生成） | `analysis/README.md` |
| 暂存原文 | `inbox/<account-slug>/<任意可辨识文件名>.md` | `inbox/jiqizhixin/2026-12-15-roi.md` |
| 暂存分析 | 与原文同目录，任意文件名，推荐 `<原文名>.analysis.md` | `inbox/jiqizhixin/2026-12-15-roi.analysis.md` |

说明：

- **文件名中的日期是发布日期**，不是入库日期；入库日期保存在 `archived_at`。
- 分析文件名带 `<account-slug>` 前缀，同一专题内即使多账号同日发同标题文章也不会混淆；哈希仍保证全局唯一。
- `inbox/` 中的文件名不需要符合归档规范，`ingest` 会重新推导规范路径。归档后 `inbox` 中的暂存文件可用 `--cleanup` 删除（只会删 `inbox/` 下的文件）。
- `README.md`、`INDEX.md`、`claims.yaml` 为保留文件名，不要用它们命名账号、专题或文章。

## 6. 结论编号与展示编号

| 编号 | 格式 | 作用域 | 生成方式 |
| --- | --- | --- | --- |
| `article_uid` | `<account>:<YYYY-MM-DD>:<short_hash>` | 全局 | 由来源与日期推导 |
| 结论 ID | `C-001`、`C-002`…（至少 3 位数字） | 专题账本内 | `ingest` 按 `next_claim_number` 递增分配，永不复用、永不重排 |
| 冲突组编号 | `CF-01`、`CF-02`… | 专题汇总展示 | 渲染时按结论编号排序临时分配，不落盘；冲突解除后自动消失 |

分析暂存文件里的 `claims[].key`（如 `c1`、`c2`）只是该次分析内部的临时引用键，入库后由 `claim_effects` 映射到正式的 `C-xxx`（`supports` / `duplicate` 不产生新 ID）。

## 7. 不可变与重命名政策

- `accounts/**/articles/**`、`analysis/topics/**/analyses/**` 入库后视为档案，**不原地改名、不覆盖**。
- 如果同一 `source_url` 的标题、发布时间或正文与归档不一致，`ingest` 会拒绝并提示走修订流程；不允许通过改文件名“修正”。
- 专题 slug 在创建后不建议修改（账本、分析与摘要都以其为路径与 `topic` 字段）。确需更名时，按 [workflow.md](workflow.md) 的“迁移与修订”执行，并同步更新 `taxonomy/topics.yaml`、目录与所有引用的 `topic`。
