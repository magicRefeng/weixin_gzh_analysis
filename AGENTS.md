# AGENTS.md

本仓库用于持续归档技术类微信公众号文章并维护专题学习汇总。任何 AI Agent 在此工作区操作时，遵循以下约束：

## 先读规则

- 架构与设计原因：`docs/architecture.md`
- 命名规则：`docs/naming.md`
- 完整入库、修订与冲突处理流程：`docs/workflow.md`
- WorkBuddy 每日自动任务契约（同步、密钥、发布、并发）：`docs/workbuddy-automation.md`
- 分析任务：`prompts/analyze-article.md`
- 模板：`templates/raw-article.md`、`templates/analysis.md`

## 硬性约束

1. **不要手工编辑自动生成或自动维护的文件**：
   - `accounts/*/INDEX.md`
   - `analysis/README.md`
   - `analysis/topics/*/README.md`
   - `analysis/topics/*/claims.yaml`
   - `taxonomy/topics.yaml`（新专题由 `ingest` 自动登记；人工修改仅限维护者调整元信息）
2. **不要修改或重命名已归档的原文与分析文件**：`accounts/**/articles/**`、`analysis/topics/**/analyses/**` 是档案。需要修正时走 `docs/workflow.md` 的修订流程。
3. 原文只能通过 `python scripts/repo.py ingest` 归档；分析只能通过 `python scripts/repo.py ingest <原文> --analysis <分析> [--cleanup]` 入库。脚本会拒绝覆盖、重复分析与失效的 `targets`。
4. 新文章原文放 `inbox/<account-slug>/`，账号必须已登记在 `accounts.md`；没有账号时使用 `python scripts/repo.py add-account ...`。
5. 分析必须包含可核验的 `evidence`，不得编造原文中的数据、引文或来源；关系选择宁可保守：不确定是 `new`/`supports` 时写 `new`，不确定是 `supersedes`/`conflicts` 时写 `conflicts`。
6. 完成后运行 `python scripts/repo.py validate` 与 `python -m unittest discover -s tests -v`。校验失败时修复根因，不要改校验器或生成文件来“通过”。
7. 同一时间只处理一个分析入库任务；不要并发修改账本。新专题、`conflicts`、`supersedes` 必须在最终回复、提交摘要或 PR 描述中明确标注，供人工复核。

## WorkBuddy 每日自动任务

- 本仓库只用于存放规则与产物，**不在 GitHub 上配置 Actions**；每日任务由 WorkBuddy 自动任务触发，完整契约见 `docs/workbuddy-automation.md`。
- **先同步再执行**：任务启动后、读取或改动任何文件前，先运行 `bash scripts/cloud_sync.sh`。只有看到 `cloud_sync: 已同步 origin/main @ <sha>` 才可继续；同步失败、工作区不干净或分支不对时立即终止，禁止在过期 checkout 上工作。
- **密钥只在 WorkBuddy 运行环境 / 系统凭据存储**：不写入仓库、分析、日志、提交信息、clone URL 或 git remote。本地 `.env` 已被忽略；变量名见 `.env.example`。本仓库脚本不读取模型密钥。
- **产物由仓库作者身份提交并推送 `main`**：通过 `validate` + 测试后，以 `magicRefeng <magicRefeng@126.com>` 提交（不用 AI 身份）并确认 `origin/main` 未前进再 `git push origin main`；若 `main` 受保护，改推 `bot/daily-<日期>` 分支并在报告中说明，禁止强推。

## 常用命令

```bash
bash scripts/cloud_sync.sh      # WorkBuddy 自动任务启动门禁：干净工作区快进到 origin/main
python scripts/repo.py validate
python scripts/repo.py rebuild
python scripts/repo.py topics
python scripts/repo.py ingest inbox/<account>/<file>.md [--analysis inbox/<account>/<file>.analysis.md] [--cleanup]
python scripts/repo.py add-account --slug <slug> --name "<名称>" --focus "<跟踪重点>" --cadence weekly
```
