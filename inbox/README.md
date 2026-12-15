# inbox · 新文章暂存区

本目录是文章进入仓库的唯一入口，采集器、人工或 Agent 都把待处理文件放在这里。`ingest` 会校验并把内容写入规范归档路径；本目录中的文件不是最终归档。

```text
inbox/
└── <account-slug>/                 # 必须与 accounts.md 中的 slug 一致
    ├── 2026-12-15-roi.md           # 原文：模板见 templates/raw-article.md
    └── 2026-12-15-roi.analysis.md  # 分析：模板见 templates/analysis.md
```

## 原文文件

front matter 最小字段：

| 字段 | 必填 | 说明 |
| --- | --- | --- |
| `schema_version` | 是 | 固定为 `1` |
| `account` | 是 | `accounts.md` 中的公众号 slug；账号需为 `active` |
| `title` | 是 | 文章原始标题，完整保留，用于生成文件名片段与展示 |
| `source_url` | 是 | 公众号文章链接，域名必须为 `mp.weixin.qq.com`；可带跟踪参数，入库时规范化 |
| `published_at` | 是 | 带时区的 ISO 8601（推荐 `+08:00`），或 `YYYY-MM-DD`；不要写无时区 datetime |
| `collected_at` | 否 | 采集时间；缺省等于 `archived_at` |
| `author` / `digest` | 否 | 作者、摘要 |
| `repost_of` | 否 | 转载时填写原文的 `article_uid`（`<account>:<YYYY-MM-DD>:<8位hash>`）；正文与已有文章完全相同时必填 |

原文正文直接写在 front matter 之后。归档后的 `archived_at`、`article_uid`、`content_hash`、`short_hash` 由脚本自动生成，不需要手填；即使手填也会被校验覆盖。

## 分析文件

由分析人/LLM 依据 [`prompts/analyze-article.md`](../prompts/analyze-article.md) 生成，front matter 字段说明见 [`templates/analysis.md`](../templates/analysis.md)。要点：

- `topic`：已有专题填 slug，新专题填新的合法 slug，并同时给出 `topic_title`、`topic_description`（新专题必填）；已有专题的 title 必须与注册表一致。
- `claims`：至少 1 条；每条必须有 `key`、`kind`、`statement`、`evidence`、`confidence`、`scope`、`relation`、`targets`、`note`。
- `targets` 必须引用当前专题 `README.md` / `claims.yaml` 中仍有效的 `C-xxx` 编号，不能引用已替代的编号。
- 一个专题内每篇文章只能入库一次分析；需要修正时不要新建第二个分析文件。

## 命令

```bash
# 1) 仅归档原文（索引中显示“待分析”）
python scripts/repo.py ingest inbox/<account>/<file>.md

# 2) 原文 + 分析一起入库，成功后清理 inbox 暂存
python scripts/repo.py ingest inbox/<account>/<file>.md \
  --analysis inbox/<account>/<file>.analysis.md --cleanup

# 3) 原文已归档，直接传归档路径做第二步
python scripts/repo.py ingest accounts/<account>/articles/YYYY-MM/<file>.md \
  --analysis inbox/<account>/<file>.analysis.md --cleanup
```

`--cleanup` 只会删除 `inbox/` 目录内的暂存文件；校验或关系错误发生在写盘前，不会产生半成品（详见 [docs/workflow.md](../docs/workflow.md)）。
