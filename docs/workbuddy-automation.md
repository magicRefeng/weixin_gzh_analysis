# WorkBuddy 每日自动任务与仓库运行手册

本仓库的定位是**产物与规则仓库**：GitHub 只保存提示词、规则、原文归档、分析、专题账本和生成的汇总；**不在 GitHub 上配置 Actions/自动任务**。每天由 **WorkBuddy 自动任务**触发执行：先同步最新 `main`，再按规则采集/分析/入库，校验通过后以仓库作者身份提交并推送产物。

## 1. 参考仓库机制与落地方式

参考 `magicRefeng/daily_trading_report` 的做法：

| 机制 | 参考仓库 | 本仓库的落地 |
| --- | --- | --- |
| 任务步骤入库 | `AGENTS.md`、`prompt/*_task_guide.md`、`prompt/*_prompt.txt` | `AGENTS.md`、`prompts/analyze-article.md`、`docs/workflow.md`、本文件；WorkBuddy 自动任务先读仓库再执行 |
| 先拉取再执行 | 每个任务手册“步骤 0：拉取代码仓库” | 启动强制运行 `bash scripts/cloud_sync.sh`：干净工作区 + `main` 快进到 `origin/main` + 校验 HEAD 一致 |
| 每日自动执行 | 平台定时任务在空沙盒运行 | WorkBuddy 运行中的自动任务每天 06:30（Asia/Shanghai）运行，是唯一调度入口；已暂停任务不参与执行 |
| 产物写回 Git | `script/auto_commit.sh` 提交推送 | 校验/测试通过后，以仓库作者 `magicRefeng <magicRefeng@126.com>` 提交并推送 `main`；**不使用 AI 身份** |
| 规则闭环 | 晚报提取规则自动更新 `rules.md` | 分析内容只经 `ingest` 更新结构化 `claims.yaml` 与生成文件；治理文档/提示词只由人工提交，避免模型改写规则 |
| 密钥隔离 | `.env` 忽略、环境变量优先 | 密钥只在 WorkBuddy 运行环境/凭据存储中；`.env.example` 只列变量名；不写进仓库、远程 URL 或日志 |

不照搬的地方：

- 不把 Token 拼进 clone URL / remote（会进入 `.git/config`、进程参数和错误日志）；
- 不让报告内容用 `sed/awk` 改写 `AGENTS.md`/`README.md`（脆弱且容易被文章文本注入）；
- 不使用单一超大 `rules.md` 全量投喂（本仓库按专题拆分 `claims.yaml`，分析只读目标专题）；
- 不在 GitHub 上跑 Actions，也不要求 PR：自动任务本身先同步、再执行、通过 `validate` + 测试后才提交，直接推送 `main`；人工修改仍可走分支/PR。

## 2. 自动任务执行契约

WorkBuddy 自动任务在自己的任务工作区中运行（首次为空目录），仓库放在该工作区下的 `weixin_gzh_analysis/`；GitHub 远程为 `origin` → `https://github.com/magicRefeng/weixin_gzh_analysis.git`（`main`）。

### 步骤 0：注入凭据、获取仓库并同步最新 `main`（强制）

**云端可移植凭据**：自动任务提示词中携带 `GITHUB_TOKEN`（真实令牌只保存在 WorkBuddy 自动任务配置中，进入仓库文件的只有变量名）。每次任务在空沙盒/云端运行时由步骤 0 注入环境变量并落到仓库外的受限文件，不依赖本机钥匙串或预先登录环境：

```bash
export GITHUB_TOKEN='<自动任务提示词中的 GitHub 令牌>'
export WEREAD_COOKIE='<自动任务提示词中的完整微信读书 Cookie>'
mkdir -p "$HOME/.config/wechat-watch" && chmod 700 "$HOME/.config/wechat-watch"
(umask 077 && printf '%s' "$GITHUB_TOKEN" > "$HOME/.config/wechat-watch/github_token")
git config --global credential.https://github.com.helper \
  '!f() { test "$1" = get || exit 0; echo username=magicRefeng; echo "password=${GITHUB_TOKEN:-$(cat "$HOME/.config/wechat-watch/github_token" 2>/dev/null)}"; }; f'

REPO="$PWD/weixin_gzh_analysis"
if [ ! -d "$REPO/.git" ]; then
  git clone https://github.com/magicRefeng/weixin_gzh_analysis.git "$REPO"
fi
cd "$REPO"
bash scripts/cloud_sync.sh
```

要求：

- 凭据通过环境变量 `GITHUB_TOKEN` 提供；git 凭据助手只从环境变量或 `$HOME/.config/wechat-watch/github_token`（权限 600）读取，**不写进 remote URL、`.git/config`、仓库文件、日志或提交**。后续每条新 shell 不会保留 `export`，由文件兜底；任务结束/沙盒销毁后文件随之消失，下次运行由提示词重新生成。
- 仓库目录不存在时先 `clone`（用上述凭据助手认证）；已存在时直接由 `cloud_sync.sh` 快进。
- 输出 `cloud_sync: 已同步 origin/main @ <完整SHA>` 才可继续；失败、工作区不干净、分支不对、HEAD 与 `origin/main` 不一致时立即终止并报告，禁止在旧/脏内容上操作。
- 后续所有命令都在 `$REPO`（即 `weixin_gzh_analysis/`）内执行；读取的 `accounts.md`、`taxonomy/topics.yaml`、`prompts/`、`analysis/` 才是最新版本。

### 步骤 1：预检

```bash
python3 -m pip install -r requirements.txt   # 环境缺依赖时
python3 scripts/repo.py validate
python3 -m unittest discover -s tests -v
```

- 任一失败：不采集、不分析、不提交，报告错误后结束。
- 读取 `accounts.md` 判断今日应巡检账号：

| `accounts.md` 的 `建议频率` | 巡检日 |
| --- | --- |
| `daily` | 每天 |
| `每周 3–5 次` | 周一、周三、周五 |
| `weekly` | 周一 |
| 其他值/`待定` | 暂不自动采集，报告中提示补全 |

- 仅处理 `状态 = active` 的账号；`paused`/`archived` 跳过。

### 步骤 2：采集近期文章

对今日应巡检账号，用可用搜索/抓取工具查找最近文章：

- 只采集**发布时间在最近 7 天内**、`source_url` 规范化后未出现在 `accounts/<slug>/articles/` 与 `inbox/` 中的文章；已处理的不可重复采集。
- **广告过滤（写入 `inbox/` 和 `ingest` 前必须执行）**：根据标题、摘要、正文结构与正文内容判断。明确标注“广告/推广/赞助/商业合作”，或以课程/商品/服务售卖、优惠码、限时优惠、扫码引流、购买链接、外部表单/二维码转化为主要目的的文章，一律跳过并在报告中记录“广告内容”。不要把正文中仅为技术示例提及广告/platform/二维码的正常技术文章误判为广告；无法确定时保守跳过并注明待人工复核。
- 每个账号每次最多采集 **2 篇**（优先最新），单次任务合计最多 **6 篇**；超出的留待下一次并写入报告。
- **必须取得完整正文、原始标题、来源链接、发布时间** 才写入 `inbox/<account>/<文件名>.md`（模板 `templates/raw-article.md`）。只拿到搜索摘要、链接打不开、正文明显不完整或为转载聚合页时跳过并记录原因，不得根据标题/摘要编造正文。
- 写作时保持原文观点与来源，不加入分析评论；`source_url` 优先用公众号原文链接（`source_kind` 缺省即 `wechat`）；确实拿不到原文时可用官方技术站/镜像页并在 front matter 标注 `source_kind: official` 或 `mirror`，不得伪造原文链接；`published_at` 带时区（`+08:00`）。

已知来源快捷入口（优先于泛搜索）：

- **dolphin07**：三个栏目主页可直接 HTTP 获取（`hid=1/2/3`）：
  - `http://mp.weixin.qq.com/mp/homepage?__biz=Mzg3NjgyODE2MQ==&hid=1&sn=8d9dc167a7ed48706d39e3f16fd0ec25&scene=18`
  - `http://mp.weixin.qq.com/mp/homepage?__biz=Mzg3NjgyODE2MQ==&hid=2&sn=659c61241db01b62687a394e3455c909&scene=18`
  - `http://mp.weixin.qq.com/mp/homepage?__biz=Mzg3NjgyODE2MQ==&hid=3&sn=35b412a49ad110a69c3f5bac55fd9c96&scene=18`
  - 每个主页含多个页签（`cid=0,1,2...`）；首屏内嵌 `var data={appmsg_list,cate_list}` 只是部分/当前页签数据，必须对每个 `cid` 调用 `...&cid=<页签>&begin=<偏移>&count=20&action=appmsg_list&f=json`（POST）并依据 `has_more` 分页取全，再按 `link` 去重；本期已枚举三页所有页签（共 19 篇，2026-05-24 至 12-05）。
  - 文章页直接请求会返回 `wappoc_appmsgcaptcha`（环境异常）；用真实浏览器打开文章链接，模拟点击“去验证”并完成滑块拼图后，同一浏览器会话可加载完整正文（验证一次后可连续读取后续文章）。正文标题/发布时间以页面 `msg_title`、`ct` 为准。若自动验证失败，记录并跳过，不得用摘要代替正文。
  - **自动任务只做增量**：以 `accounts/dolphin07/articles/` 已归档最新发布日期为界，只取之后新发布且 `source_url` 未归档的文章；不重复回补历史。
- **美团技术团队**：官网历史页 `https://tech.meituan.com/history.html` 可枚举文章链接与日期，正文可抓取，可作为 `source_kind: official`。
- **腾讯技术工程 / 阿里技术 / 字节跳动技术团队**：Wechat2RSS 公开 Feed（每个仅最新 20 条，适合每日增量；需核对是否已归档）。
- **dolphin07 / 架构师（JiaGouX）/ 玄姐聊 AGI**：三个账号每次巡检都固定执行微信读书补充通道（详见 §8），不再以“主来源无新增”为触发条件。执行顺序必须是：先尝试公众号原文（栏目页/原文链接/必要的浏览器验证）→ 再运行 `scripts/weread_collect.py --dry-run` 比对 → 最后正式写入。若公众号原文可采，优先保留公众号原文及其 `source_url`/正文；微信读书只用于发现和补缺，不得覆盖或重复入库。公众号原文采集失败时，才采用微信读书还原的微信原文内容。架构师五个 `appmsgalbum` 合集仅作一次性历史初始化（已归档 219 篇，不重复扫描）。
- **跨来源去重与原文优先**：同一篇文章被公众号原文、微信读书、镜像/搜索同时发现时，以规范化 `source_url`、标题、发布日期和正文相似度综合判重；当前批次优先使用公众号原文。若镜像/微信读书候选已先写入 `inbox/`，在正式 `ingest` 前必须清理候选并以公众号原文候选替换；已归档档案不手工修改，需按 `docs/workflow.md` 的修订流程处理。
- **补充通道（微信读书）**：对上述三个账号是固定步骤；其他账号可按需使用。它只写 `inbox/<slug>/`，仍需走正常 `ingest`；命中风控或缺少 Cookie 时只记录、不阻断其他账号。

### 步骤 3：归档、分析、入库

逐篇执行：

```bash
python3 scripts/repo.py ingest "inbox/<account>/<原文>.md"
```

然后按 `prompts/analyze-article.md` 阅读已归档原文并写分析到 `inbox/<account>/<原文>.analysis.md`（模板 `templates/analysis.md`）：

```bash
python3 scripts/repo.py ingest "inbox/<account>/<原文>.md" \
  --analysis "inbox/<account>/<原文>.analysis.md" --cleanup
```

- 专题归属、`new`/`supports`/`duplicate`/`supersedes`/`conflicts`、`targets` 必须依据当前专题 `README.md` 与 `claims.yaml`；不能凭记忆或猜编号。
- 分析必须给出可核验的 `evidence`；不能获取全文或无法判断时跳过该篇，**绝不编造**数据、引文或来源。
- 若某篇分析多次无法通过校验，保留“已归档原文、待分析”的状态并跳过该篇（不提交半成品分析），在报告中列出待人工处理项。
- 不手工编辑 `claims.yaml`、专题 `README.md`、`analysis/README.md`、`accounts/*/INDEX.md`；所有更新只经 `ingest` / `rebuild`。

### 步骤 4：校验

```bash
python3 scripts/repo.py validate
python3 -m unittest discover -s tests -v
```

只有两者全部通过才进入提交。若自动生成文件过期，运行 `python3 scripts/repo.py rebuild` 后重新校验。

### 步骤 5：提交并推送产物（仓库作者身份）

提交身份固定为仓库作者，不使用 AI/机器人身份：

```bash
git status --short
git add accounts.md accounts/ analysis/ taxonomy/ inbox/
git -c user.name=magicRefeng -c user.email=magicRefeng@126.com \
  commit -m "auto: 每日公众号文章分析与入库 YYYY-MM-DD（N 篇）"
```

推送前确认远程 `main` 未在任务期间前进：

```bash
git fetch origin
if [ "$(git rev-parse HEAD^)" != "$(git rev-parse origin/main)" ]; then
  echo "origin/main 已前进：停止推送，需要按下方规则 rebase 并重跑 ingest" >&2
  exit 1
fi
git push origin main
```

- 没有新增/变更文章时：不创建空提交，直接输出“今日无新增”报告。
- 若 `origin/main` 前进：保留 `inbox/` 未入库输入，`git rebase origin/main` 后重新运行 `ingest`/`rebuild`/校验；**不要手工合并 `README.md`/`INDEX.md`/`claims.yaml`**。若编号/目标变化导致分析失效，按最新账本修改分析文件；无法安全重跑则中止并报告。
- 若 `main` 被分支保护拒绝直接推送：改为推送 `bot/daily-YYYYMMDD` 分支，并在报告中说明，不强制推送。
- 若认证失败：保留本地提交，报告提交 SHA 与错误；不得把令牌写进仓库、`.env`、日志或远程 URL。检查自动任务提示词中的 `GITHUB_TOKEN` 是否仍有效，以及步骤 0 的凭据文件与凭据助手是否已创建。

### 步骤 6：任务摘要

输出紧凑报告：

- 同步后的提交 SHA；
- 今日巡检账号、采集/归档/分析数量、跳过文章及原因；
- 新专题、`conflicts`、`supersedes` 与需要人工复核的点；
- `validate` 与测试结果；
- 提交 SHA、是否推送成功（或失败原因）。

## 3. WorkBuddy 自动任务提示词

自动任务的调度配置保持极简，业务规则由本仓库承载；下面是对应的自包含提示词（如修改任务范围，同步更新本文件与自动任务配置）：

```text
你是 wechat-tech-watch 仓库的每日自动任务执行者。你运行在 WorkBuddy 自动任务的独立工作区中，仓库放在该工作区下的 weixin_gzh_analysis/；远程 origin 为 https://github.com/magicRefeng/weixin_gzh_analysis.git（main）。GitHub 仅存储产物与规则，不使用 GitHub Actions。

步骤 0（注入凭据、获取仓库并同步，强制）：
export GITHUB_TOKEN='<自动任务提示词中的 GitHub 令牌>'
export WEREAD_COOKIE='<自动任务提示词中的完整微信读书 Cookie>'
mkdir -p "$HOME/.config/wechat-watch" && chmod 700 "$HOME/.config/wechat-watch"
(umask 077 && printf '%s' "$GITHUB_TOKEN" > "$HOME/.config/wechat-watch/github_token")
git config --global credential.https://github.com.helper '!f() { test "$1" = get || exit 0; echo username=magicRefeng; echo "password=${GITHUB_TOKEN:-$(cat "$HOME/.config/wechat-watch/github_token" 2>/dev/null)}"; }; f'
REPO="$PWD/weixin_gzh_analysis"
若 "$REPO/.git" 不存在，执行 git clone https://github.com/magicRefeng/weixin_gzh_analysis.git "$REPO"（凭据由上述环境变量/凭据助手提供，禁止把令牌写进 URL 或仓库文件）。
然后 cd "$REPO" 并运行 bash scripts/cloud_sync.sh；只有输出“已同步 origin/main @ <sha>”才继续，失败立即结束并报告。后续所有命令都在该仓库目录内执行。

开始业务操作前阅读仓库中的 AGENTS.md、docs/workbuddy-automation.md、docs/workflow.md、prompts/analyze-article.md、templates/raw-article.md、templates/analysis.md、accounts.md、taxonomy/topics.yaml。

按以下步骤执行：
0. 已由上面的获取仓库并同步步骤完成；未成功不得继续。
1. 安装依赖（如缺失）并运行 python3 scripts/repo.py validate 与 python3 -m unittest discover -s tests -v；失败则停止。
2. 读取 accounts.md，确定今日应巡检的 active 账号：建议频率 daily 每天；每周 3–5 次在周一/三/五；weekly 在周一；其他值跳过并提示。
3. 用可用的搜索/抓取工具查找这些账号最近 7 天内发布的文章：排除 source_url 已出现在 accounts/ 或 inbox/ 的文章；每账号最多 2 篇、本次合计最多 6 篇。必须取得完整正文、原标题、原文链接、带时区的发布时间，才写入 inbox/<slug>/；只有摘要或网页打不开就跳过记录原因，绝不编造正文、数据或引文。
4. 对每篇原文：先 python3 scripts/repo.py ingest <原文> 归档；再按 prompts/analyze-article.md 写分析文件到 inbox，再运行 python3 scripts/repo.py ingest <原文> --analysis <分析> --cleanup。专题归属与 targets 必须依据目标专题最新 README.md 与 claims.yaml；不编造证据。无法生成合格分析的文章保留“已归档、待分析”并在报告说明，不提交半成品分析。
5. 运行 python3 scripts/repo.py validate 与 python3 -m unittest discover -s tests -v；全部通过才提交；必要时 rebuild 后重验。不要手工改 claims.yaml、README.md、INDEX.md 或治理文档。
6. 有产物变更时，使用仓库作者身份提交：git add accounts.md accounts/ analysis/ taxonomy/ inbox/ 后执行 git -c user.name=magicRefeng -c user.email=magicRefeng@126.com commit -m "auto: 每日公众号文章分析与入库 YYYY-MM-DD（N 篇）"。推送前 git fetch origin 并确认 HEAD^ 等于 origin/main；若远程前进则停止推送，按 docs/workbuddy-automation.md 处理（rebase 后重跑 ingest，无法安全重跑则报告）。然后 git push origin main；若被保护则改为推送 bot/daily-YYYYMMDD 分支并说明。禁止强推，禁止把令牌写入仓库/日志/URL。无变更时不提交。
7. 按 §9 将本次新增的有效分析所对应的专题精华同步到 ima；没有新增有效分析则跳过，不重复上传。ima 失败不阻塞 GitHub 提交，但必须在报告说明。
8. 最终报告：同步 SHA、巡检账号、采集/归档/分析/跳过数量及原因、新专题/冲突/替代项、ima 同步/跳过/失败清单、validate 与测试结果、提交 SHA 与推送状态。
```

## 4. 巡检节奏

`accounts.md` 的 `建议频率` 是巡检节奏，自动任务每天都会运行，但只对“今日应巡检”的账号联网采集：

- `daily`（dolphin07、架构师、玄姐聊 AGI）：每天采集；
- `weekly`（阿里技术、腾讯技术工程、字节跳动技术团队、美团技术团队）：周一采集；
- 调整频率只需修改 `accounts.md`，下一次自动任务同步 `main` 后生效。

## 5. WorkBuddy 运行环境与密钥

仓库内**不保存真实密钥**。为支持云端/空沙盒任务，GitHub 令牌保存在 **WorkBuddy 自动任务配置的提示词**中（仅此一处），每次任务由步骤 0 注入环境变量并落到仓库外的运行时凭据文件：

| 凭据 | 用途 | 存放与注入方式 |
| --- | --- | --- |
| GitHub 令牌（`GITHUB_TOKEN`） | 克隆、拉取并推送 `main` | 存于 WorkBuddy 自动任务提示词；运行时步骤 0 `export GITHUB_TOKEN=...` 并写入 `$HOME/.config/wechat-watch/github_token`（600），由 git 凭据助手读取；不依赖本机钥匙串；**不写入仓库、`.env`、`.git/config`、remote URL 或日志**。轮换令牌时需同步更新自动任务配置 |
| 模型服务密钥 | WorkBuddy Agent 自身调用模型 | 由 WorkBuddy 管理；不写入仓库/文章/提示词 |
| 采集所需凭证（可选） | 若接入需登录的采集源 | 仅放环境/凭据存储；当前采集通过可用搜索/抓取工具完成 |
| 微信读书 Cookie（`WEREAD_COOKIE`） | 微信读书补充采集通道（§8） | 存于 WorkBuddy 自动任务配置/运行环境；每次任务由步骤 0 注入 `WEREAD_COOKIE` 环境变量（本地调试可用 `WEREAD_COOKIE_FILE` 指向仓库外文件）；脚本默认先续期，**不写入仓库、`.env`、日志、报告或 Git 历史**；文件来源仅在续期成功后原子写回原文件（600）。Cookie 含个人登录态，泄露或账号风控时立即轮换 |

- 令牌权限：fine-grained PAT 至少需要该仓库 **Contents: Read and write**；仓库不含 workflow 文件，因此 **Workflows 权限非必需**。
- 本地 `.env` 已被忽略，模板见 `.env.example`；云端/自动任务不读取仓库内 `.env`。
- 自动任务上报前检查日志/命令输出不含密钥；如怀疑泄露立即轮换凭据，并同步更新自动任务提示词。
- 令牌不出现在提交信息、分析 front matter、`inbox/` 或任何仓库文件中。

## 6. 并发与失败处理

| 场景 | 处理 |
| --- | --- |
| 同时有多个写账本的任务 | 禁止。WorkBuddy 自动任务固定单实例/单并发；手工运行前先确认没有自动任务在执行 |
| 任务期间 `origin/main` 被其他提交推进 | 推送前检查失败 → `git rebase origin/main` 后重新运行 `ingest`/`rebuild`/校验；无法安全重跑则保留本地提交并报告，不手改生成文件 |
| `cloud_sync.sh` 报工作区不干净/分支不对/未推送提交 | 任务终止并报告；禁止用 `reset --hard` 覆盖未提交内容 |
| 校验或测试失败 | 不提交、不推送；修复后重跑；无法修复则报告并保留“待分析”原文 |
| 文章无法可靠获取全文 | 跳过并记录；不得用摘要/猜测补写 |
| 推送认证失败 | 保留本地提交并报告 SHA 与错误；检查 WorkBuddy 运行环境凭据后重试 |
| 分支保护拒绝直接推送 | 推送 `bot/daily-YYYYMMDD` 分支并报告，不强制推送 |

## 7. 任务运行检查清单

- [ ] 已运行 `bash scripts/cloud_sync.sh` 并记录 `HEAD == origin/main` 的 SHA。
- [ ] 预检 `validate` 与测试通过。
- [ ] 只采集最近 7 天内、未归档、全文可获取的文章；无编造内容。
- [ ] 所有写入通过 `ingest`/`rebuild`，未手改账本与生成文件。
- [ ] 发布前 `validate` 与测试再次通过。
- [ ] 提交作者/提交者均为 `magicRefeng <magicRefeng@126.com>`。
- [ ] 已确认推送前 `origin/main` 未前进；未强推；未把密钥写入仓库/日志。
- [ ] 最终报告列出新专题、冲突、替代、跳过原因与推送结果。
- [ ] 若使用微信读书补充通道：Cookie 未写入仓库/日志；续期结果已脱敏报告；命中风控已停并报告；产物经 `ingest` 入库。
- [ ] 按 §9 同步本次有有效分析增量的专题精华到 ima；同名旧版已替换，无增量不重复上传；失败已报告。

## 8. 微信读书补充采集通道

`scripts/weread_collect.py` 把微信读书当作“公众号最新文章发现器”：读取目标号最新一篇（或前 N 篇）文章的元信息与正文，还原成微信原文直链，规范化去重后写入 `inbox/<slug>/`，再按正常流程 `ingest`。对 **dolphin07、架构师（JiaGouX）、玄姐聊 AGI** 三个账号，它是每日巡检的**固定补充步骤**；其他账号可按需使用。只在微信读书已收录的号上有效，且有收录延迟。架构师合集历史只做一次性初始化，不重复扫描。

### 8.1 接口与原理

| 接口 | 作用 | 说明 |
| --- | --- | --- |
| `GET /api/mp/cover?bookId=` | 最新一篇的 reviewId / 标题 / 封面 | 默认主路径，稳定 |
| `GET /web/mp/articles?bookId=&offset=0` | 文章列表 | 可选 `--use-list`；部分 Cookie 返回 `-2041`，脚本自动回退 cover |
| `GET /web/mp/content?reviewId=` | 正文 HTML | 提取 `#js_content`（回退 `rich_media_content`），转 Markdown；`cover` 不含发布时间时从页面 `var ct` 兜底解析 |
| `GET /web/shelf/bookIds` | 检查登录态 | 排查用，不在采集路径 |
| `POST /web/login/renewal` | 续期并获取新 `wr_skey` | 采集前默认调用；请求体 `{"rq":"%2Fweb%2Fbook%2Fread","ql":false}`；`succ=1` 或 `errCode=-12013`（网页版视为续期成功），且 `Set-Cookie` 含新 `wr_skey` 时采用 |

- `bookId = MP_WXS_<__biz 的 base64 解码>`（如 `MzAwNjQwNzU2NQ==` → `MP_WXS_3006407565`）；脚本从 `KNOWN_BIZ` 按 slug 推导，或由 `--biz` / `--book-id` 显式指定。已登记 `jiagoux`、`dolphin07`、`beautyarch`（玄姐聊 AGI，`MzIzODIzNzE0NQ==` → `MP_WXS_3238237145`）。
- 原文直链：从 `reviewId`（形如 `<bookId>_<token>`）剥离 bookId 前缀得到 token，并把微信读书写成 `~` 的字符还原为 `_`，拼成 `https://mp.weixin.qq.com/s/<token>`；`mpInfo.originalId` 可作兜底。
- 依赖仅标准库 + 仓库内 `wxrepo.utils`；`requirements.txt` 无需新增。

### 8.2 凭据注入（强制，不落盘）

Cookie 只从环境变量读取，脚本任何输出（含报告、错误）都不会打印 Cookie：

```bash
# 方式一：直接注入（由 WorkBuddy 运行环境/凭据提供，不写入仓库）
export WEREAD_COOKIE='wr_vid=...; wr_skey=...; wr_rt=...'

# 方式二：指向仓库外的凭据文件
export WEREAD_COOKIE_FILE="$HOME/.config/wechat-watch/weread_cookie"
```

从已登录的 `weread.qq.com` 打开开发者工具 → Network → 任一请求 → Request Headers → 复制完整 Cookie。新版无需 `x-wr-ticket`。

自动任务每次启动都会先调用 renewal，用长期登录态换取新的 `wr_skey`，因此日常只需要维护有效的 `wr_vid`、`wr_rt` 等长期字段。`wr_skey` 仍会按服务端规则短期过期，但不再需要每天手工复制。若服务端未来同时轮换 `wr_rt`，则以长期凭据实际失效时的告警为准。

### 8.3 用法

```bash
# 自检（纯函数，无需网络/Cookie）
python3 scripts/weread_collect.py --self-test

# 默认先续期再采集；排查时可显式跳过续期
WEREAD_COOKIE=... python3 scripts/weread_collect.py --slug jiagoux --max 1 --dry-run --no-renew

# 采集某账号最新 2 篇（默认先续期；先 dry-run 看报告，确认无误再正式写）
WEREAD_COOKIE=... python3 scripts/weread_collect.py --slug jiagoux --max 2 --dry-run
WEREAD_COOKIE=... python3 scripts/weread_collect.py --slug jiagoux --max 2

# 未知 __biz 的账号：显式传 biz 或 bookId
WEREAD_COOKIE=... python3 scripts/weread_collect.py --slug beautyarch \
  --biz '<该号 __biz>' --max 1
```

退出码：`0` 正常（含无更新/已归档全跳过）；`2` 认证或风控（无 Cookie、Cookie 失效、`-2010/-2012/-2041/-2042/-2014`）；`3` 其他配置/网络错误。自动任务据此判断：退出码 2 仅记录并跳过该通道，不反复重试。

### 8.4 安全、限频与降级

- **增量去重**：以规范化 `source_url` 与 `accounts/<slug>/articles/`、`inbox/<slug>/` 比对，已归档不再写。三个固定账号还要与当日公众号原文候选按 URL、标题、日期和正文相似度判重；**同一篇优先公众号原文**，微信读书候选不得覆盖或重复入库。
- **广告过滤**：正式写入前按 §2 的广告判定规则检查；广告、软文、课程/商品售卖、优惠码/扫码引流等内容直接跳过并记录，不进入 `ingest` 和分析流程。技术文章中的举例提及不视为广告，无法确定时保守跳过。
- **不编造**：正文不足 120 字、无 `#js_content`、缺标题或缺有效发布时间即跳过并记录原因；疑似“环境异常/需验证”不入库。
- **限频**：默认每次请求间隔 `--interval 2.0` 秒；命中风控错误码立即停止，不重试、不换号硬闯。
- **Cookie 生命周期**：默认每次采集前调用 `/web/login/renewal` 续期；返回 `succ=1` 或 `errCode=-12013`（网页版视为续期成功），且 `Set-Cookie` 含新 `wr_skey`、`wr_vid` 未变化时才使用新值；失败保留原凭据并结束该通道，不重试、不绕过。长期 `wr_rt` 失效或服务端要求重新登录时，报告并等待人工注入。Cookie 含个人登录态，按敏感凭据管理。
- **续期结果保存**：环境变量来源只在本次进程内使用新 Cookie，不落盘；`WEREAD_COOKIE_FILE` 来源且续期成功时原子写回仓库外文件（权限 600）。WorkBuddy 空沙盒不保证文件跨运行保留，因此云端标准注入仍以自动任务中的长期 Cookie 为准。
- **与仓库边界一致**：脚本只产出 `inbox/` 原文（`source_kind: wechat`），不碰账本/汇总/治理文档；关联分析仍按 `prompts/analyze-article.md` 生成。

### 8.5 与自动任务的对接

- 步骤 2 中，对当日应巡检的 **dolphin07、架构师、玄姐聊 AGI**，每次都必须先尝试公众号原文，再对本通道执行 `--dry-run` 比对；脚本默认在 `--dry-run` 和正式采集前分别续期。有新增且非广告才正式采集。其他账号可按需使用。
- 同一篇文章以公众号原文为准：公众号原文可采时，不写入微信读书重复候选；候选已暂存但未归档时，用公众号原文替换后再 `ingest`。
- 写入 `inbox/` 后按步骤 3/4 正常 `ingest` + 分析 + 校验 + 提交；广告在 `ingest` 前跳过。
- 报告中单列该通道：采集/跳过数量、使用的路径（cover/list）、续期是否成功及更新字段名、原文优先/判重结果、广告跳过数量、风控或 Cookie 失效原因（不含 Cookie 值）。

## 9. 任务结束后同步 ima 精华

目标知识库为当前已连接 ima 连接器下的「关注的技术公众号」（知识库 ID：`ima_kb_q1Q13Cag`，原名「微信用户的知识库」，2026-12-23 核实已改名）。定位时**优先按知识库 ID 匹配**，名称仅作展示与兜底，避免知识库改名后匹配失效。只同步**本次新产生且通过校验的有效分析**所对应的专题成果，不把全部原文、账本或运维文件搬进 ima。

### 9.1 同步范围

- 本次至少有一篇非广告文章完成有效分析时，推送受影响专题的 `analysis/topics/<slug>/README.md`。
- 本次新增或新建专题时，同时推送更新后的 `analysis/README.md` 总览。
- 本次没有新增有效分析、只采集到广告、只重复归档或分析失败时，不推送。
- 架构师历史合集的 199 篇自动抽取分析不单独逐篇推送；其专题汇总可随有效增量更新，但报告须注明自动抽取部分仍待人工复核。
- 不上传原文全文、`claims.yaml`、脚本、测试、Cookie 或自动任务凭据。

### 9.2 专用副本与链接

上传前在仓库外临时目录生成 ima 专用 Markdown，不改仓库源文件：

1. 文件使用稳定名称，如 `01-AI-Coding工程化与度量.md`、`00-专题分析总览.md`，便于后续更新同一份。
2. 将专题汇总中的相对链接转换为 `https://github.com/magicRefeng/weixin_gzh_analysis/blob/main/<路径>` 绝对地址，并正确 URL 编码；原文和分析链接应能在 ima 中打开。
3. 顶部注明源文件路径与同步日期；不得包含任何凭据。

### 9.3 上传与更新

1. 使用当前会话已连接的 ima 连接器，先按知识库 ID `ima_kb_q1Q13Cag` 定位并确认可写（名称仅作兜底）；目标不存在或不可写时跳过并报告，不擅自新建或改投其他库。
2. 先列出现有资料，按稳定文件名查重。同名旧版使用 REPLACE 更新，避免每天产生重复副本；新文件正常入库。
3. 本地 Markdown 按 `create_media → COS 上传 → add_knowledge` 完整流程执行，三步缺一不可。
4. 入库是异步解析；只确认“已提交入库”，不把尚未解析成功说成“已可检索”。
5. 部分失败只重试失败项一次；仍失败则报告文件名与原因，不整批重提，也不阻塞已完成的 GitHub 提交。

### 9.4 报告字段

最终报告增加：ima 目标库、推送文件清单、更新/新增/跳过数量、失败项与原因、是否已提交入库（不包含 Cookie、令牌或上传签名 URL）。