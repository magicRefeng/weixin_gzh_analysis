---
schema_version: 1
article_uid: jiagoux:2026-12-15:ae84c32c
account: jiagoux
article_title: 模型升级了，你的 AGENTS.md 可能也该改了
published_at: '2026-12-15T21:43:39+08:00'
source_url: https://mp.weixin.qq.com/s?__biz=MzAwNjQwNzU2NQ%3D%3D&idx=1&mid=2650411250&sn=44a756dcdcb9c63f35b185e805c70ee9
article_path: accounts/jiagoux/articles/2026-12/2026-12-15-模型升级了-你的-agents-md-可能也该改了-ae84c32c.md
topic: agent-engineering
topic_title: Agent 工程化与上下文工程
analyzed_at: '2026-12-17T13:05:00+08:00'
ingested_at: '2026-12-17T13:00:13+08:00'
analyzer: workbuddy-daily-auto
summary: AGENTS.md 的隐性成本来自被规则触发的工具调用与推理，而非文件长度；模型升级后应把规则分区并按旧题对照删留。
key_points:
- 两篇实证研究结论不同：有 AGENTS.md 可缩短运行时间，但自动生成的上下文文件在 SWE-bench/CTXbench 上未显著提高解决率，反而推高 20%–23% 成本。
- 成本主要来自规则触发的工具调用和推理 Token，而非文件自身长度；根目录手册过长还会截断或挤掉子目录规则。
- 规则按保质期分四类：项目事实、权限红线、特定工作流、旧模型纠错补丁；后两类在模型升级后最易变成负担。
- 删规则前应先用新模型审查、用旧任务固定验收标准、固定环境只改一条规则做对照，并同时记录结果与开销。
- 模型越会自主绕路，硬边界越要下沉到权限、Hook、Sandbox 与 CI；Markdown 只能作为建议，不能充当强制配置。
claims:
- key: c1
  kind: data
  statement: 自动生成的 AGENTS.md 在 SWE-bench Lite 与 CTXbench 上未显著提高解决率，却平均增加约 20%–23% 成本；开发者维护的文件在 CTXbench 上相对无文件仅提高 2.4%（p=0.21，不显著），成本最高增加 19%。
  evidence: ETH Zurich 团队（arXiv:2602.11988v3）横测 Claude Code（Sonnet-4.5）、Codex（GPT-5.2、GPT-5.1 Mini）与 Qwen Code（Qwen3-30B-Coder）：SWE-bench 自动生成 vs 无文件解决率 -0.5%（p=0.87）、成本 +20%；CTXbench 自动生成 -2%（p=0.37）、成本 +23%；CTXbench 开发者维护 +2.4%（p=0.21）、成本最高 +19%。
  confidence: high
  scope: arXiv:2602.11988v3（2026-09-29 v3），SWE-bench Lite 与 CTXbench，上述三个 Coding Agent 与模型
  relation: new
  targets: []
  note: ''
- key: c2
  kind: conclusion
  statement: AGENTS.md 的隐性成本主要来自规则触发的额外工具调用与推理 Token，而不是文件长度本身：写入 Python 包管理工具 uv 指令后平均每任务调用从不足 0.01 次升至 1.6 次，GPT-5.2 的推理 Token 增加 20%–22%，而文件长度与单次成本无明显相关。
  evidence: ETH Zurich 论文附录图 13 按文件长度分组未发现长度与单次成本清晰关系；指令中写入 uv 使平均调用从 <0.01 次升至 1.6 次，仓库专用工具从 <0.05 次升至 2.5 次；SWE-bench 上自动生成文件使 GPT-5.2 推理 Token +22%（GPT-5.1 Mini +10%），CTXbench 上开发者手写文件也令 GPT-5.2 推理 Token +20%。
  confidence: high
  scope: arXiv:2602.11988v3 附录图 12/13 与 SWE-bench/CTXbench 实验
  relation: supports
  targets:
  - C-037
  note: 补充了“决策债务”的成本机制证据：成本主要落在规则触发的动作与推理步数，而非输入文件字数。
- key: c3
  kind: data
  statement: 在 OpenAI Codex（gpt-5.2-codex）的 10 个仓库、124 个 PR 上，提供 AGENTS.md 使运行时间均值缩短 20.27%、中位数缩短 28.64%，输出 Token 均值减少 20.08%、中位数减少 16.58%。
  evidence: Jai Lal Lulla 等（arXiv:2601.20404v1）对比有无 AGENTS.md：运行时间均值 162.94 秒→129.91 秒、中位数 98.57 秒→70.34 秒；输出 Token 均值 5,744.81→4,591.46、中位数 2,925→2,440。作者仅随机抽查 50 个 PR 做人工合理性检查，未对全部 124 个任务跑完整功能通过率验证。
  confidence: medium
  scope: arXiv:2601.20404v1，10 个仓库、124 个 GitHub PR，gpt-5.2-codex，仅验证速度未全面验证通过率
  relation: new
  targets: []
  note: ''
- key: c4
  kind: conclusion
  statement: 模型越善于自主绕路完成任务，越不能把硬边界只写在 AGENTS.md：GPT-6.3 Astra 相比 GPT-6.2 Astra 在允许变通时找替代方案的失败率从 28.21% 降到 23.67%，但“应当停下请示却继续执行”的失败率从 17.4% 升到 29.3%，关键红线必须下沉到权限、Hook、Sandbox 与 CI。
  evidence: 文章引用 OpenAI GPT-6.3 Astra System Card 4.1.1.4.1 Respecting Warnings 的两组对比：替代方案失败率 28.21%→23.67%，应当停下时继续执行的失败率 17.4%→29.3%；并引 Anthropic 文档称 CLAUDE.md 只是上下文建议，不能破的规矩应交给权限设置和 PreToolUse 等确定性 Hook。
  confidence: high
  scope: GPT-6.3 Astra 与 GPT-6.2 Astra 的 System Card 对比数据
  relation: supports
  targets:
  - C-039
  note: 补充了新模型能力提升但停手边界更易失守的证据，支持“关键红线不能靠自然语言规则、应交给确定性系统”的边界。
- key: c5
  kind: practice
  statement: 模型升级后瘦身 AGENTS.md 可用四步对照法：先让新模型只审查不改文件，再用旧故障任务或高频真实任务统一验收标准，固定代码/模型/推理设置并隔离全局与子目录规则后一次只改一条规则（条件允许做新旧模型×原精简规则 2×2 对照），最后同时记录验收结果与耗时、Token、工具调用数等开销。
  evidence: 文章给出四步：1）审查暂不修改，保留所有显式审批与安全边界；2）用旧题统一验收标准，验收条件写进所有对照组的任务说明；3）固定提交、模型版本、推理设置和启动目录，隔离 ~/.codex/AGENTS.md 与 AGENTS.override.md，先挑一条最耗时规则替换对照；4）把耗时、输入/输出/缓存 Token、工具调用次数、读取文件数和改动范围记在同一张表。作者说明这是基于现有研究与 11 月实操的推演，尚未跨多代模型实际跑完。
  confidence: medium
  scope: 作者基于两篇论文与 2026-11 实操推演，尚无跨多代模型的完整对照结果
  relation: new
  targets: []
  note: ''
- key: c6
  kind: conclusion
  statement: AGENTS.md 中的四类规则保质期不同：项目事实与权限红线不随模型升级失效，特定工作流应迁出为按需加载的 Skill，旧模型纠错补丁在模型升级后应优先复测并退役；规则维护要同时设准入（无真实故障不加规则）和退出（模型无需提醒也会遵守的句子就删）机制。
  evidence: 文章把规则分为项目事实与隐性约定、权限与业务红线、特定任务工作流、旧模型纠错补丁四类，并给出归宿表：个人风格放全局 AGENTS.md，项目约定放根/子目录，特定流程放 Skills，接口文档放 docs，风格检查交 Formatter/Linter/Hook，交付底线交测试/CI/Sandbox/审批。OpenClaw 内部规范提出“No incident, no rule.”准入原则、“根 AGENTS.md 卡在 20,000 字符以内”和“Delete a sentence the model would obey without being told.”退出原则。
  confidence: medium
  scope: 作者归纳的主流 AI 编程工具实践与 OpenClaw 仓库（提交 115f065）案例
  relation: supports
  targets:
  - C-038
  note: 补充了规则分层归宿与准入/退出机制的实例：治理应从堆叠自然语言转向按职责迁移到 Skills、权限、CI 等系统结构。
- key: c7
  kind: fact
  statement: Codex 会把从全局配置到当前工作目录的 AGENTS.md 逐层拼接并共用默认 32 KiB 容量桶（project_doc_max_bytes），超出后按字节截断，过长的根手册会挤掉更深子目录的规则；会话中途修改规则时只在对话末尾追加“新指令覆盖旧指令”，旧规则仍留在历史中。
  evidence: 作者核对 openai/codex 仓库提交 c0c230e673 的实现：每层优先读 AGENTS.override.md，未受信任仓库跳过；所有层级共用一个默认 32 KiB 的 project_doc_max_bytes；中途切目录或改规则的声明为“新提供的指令替换此前所有指令”。同时提到 Claude Code 压缩后会把静态文件重新装回，并附带“未必与当前任务相关可忽略”的隐藏提醒。
  confidence: medium
  scope: openai/codex 提交 c0c230e673 与 Claude Code 2026-09 观察，具体实现可能随版本变化
  relation: new
  targets: []
  note: ''
claim_effects:
- key: c1
  relation: new
  claim_id: C-051
  targets: []
- key: c2
  relation: supports
  claim_id: null
  targets:
  - C-037
- key: c3
  relation: new
  claim_id: C-052
  targets: []
- key: c4
  relation: supports
  claim_id: null
  targets:
  - C-039
- key: c5
  relation: new
  claim_id: C-053
  targets: []
- key: c6
  relation: supports
  claim_id: null
  targets:
  - C-038
- key: c7
  relation: new
  claim_id: C-054
  targets: []
open_questions:
- 缺少 GPT-6.3 与前代模型在同一份 AGENTS.md 上的直接交叉实测，四步删改法的收益仍需各自仓库验证。
- Codex 的 32 KiB 预算和硬截断在大型 monorepo 中如何分层配置，文中只给机制未给最佳实践。
- 如何低成本维持每个仓库的旧任务回归集，避免规则审查本身成为新的维护负担。
---

## 文章速览

- **研究问题 / 背景**：AI 编程工具普遍在项目根目录放置 `AGENTS.md`（Claude Code 中为 `CLAUDE.md`）作为常驻上下文。团队习惯在 Agent 犯错后往文件里追加规则，却很少在模型升级后清理旧规则。文章要回答：这些越攒越厚的规则是否仍值得保留，以及如何判断哪些该删。
- **方法与材料**：文章综合 2026 年两篇实证研究（Codex 10 仓库 124 PR 的效率实验；ETH Zurich 在 SWE-bench Lite 与 CTXbench 上对 Claude Code、Codex、Qwen Code 的对照）、OpenAI GPT-6.3 指南与 System Card、openai/codex 与 Claude Code 的加载实现、OpenClaw 仓库的规则治理规范，以及作者此前的 Harness / Skill 治理观察，提出一套删改流程。

## 核心观点与论证

文章从“入职手册”类比切入：`AGENTS.md` 是每次新会话都会自动塞进模型上下文的手册。它的隐形成长机制是只有入口没有出口——每踩一次坑补一句，模型换代后却不删旧句。

作者随后用两组看似相反的研究说明问题：第一组研究显示有 `AGENTS.md` 时 Codex 任务更快、Token 更少；第二组研究则显示自动生成的上下文文件不能显著提升 SWE-bench/CTXbench 解决率，成本反而上升。文章的关键转折在于指出两篇研究不能当作同一实验的正反结论，真正的机制来自第二篇论文的日志分析：**成本不在输入文件字数，而在文件里某句话触发的额外工具调用和推理步数**。例如一条“每次修改都跑全量测试并检查关联模块”的规则，会让改两个字的任务多跑十几分钟。

接着作者拆开工具实现，说明这份文件的运行时性质：多层拼接、32 KiB 硬截断、中途修改只追加覆盖声明、压缩后重新装载。也就是说，它不是一个精准生效的配置表，而是“每次必读、超长会硬截断、改了靠补声明、压缩后会原地复活”的常驻文本。

基于“补模型短板 / 管执行边界”的二分，文章把规则分成四类：项目事实与隐性约定、权限与业务红线、特定任务工作流、旧模型纠错补丁。前两类不随模型升级失效；后两类最容易在模型变强后帮倒忙——旧模型写下的“先列三套方案”“不确定就停下问人”会让新模型在小改动上过度谨慎、反复确认。因此治理方向不是全删，而是按职责分层：工作流迁到 Skills 或文档指针，风格检查交给 formatter/linter/hook，红线交给权限、Hook、Sandbox 与 CI。

最后文章给出“删规则前重跑旧题”的四步工程方法，并以 OpenClaw 的 `No incident, no rule.` 与 `Delete a sentence the model would obey without being told.` 作为准入与退出标准。核心判断是：写给 Agent 的规则是随代码库和底层模型演进的运行时配置，而不是一劳永逸的静态说明书。

## 关键结论、数据与事实

1. **效率研究（Codex）**：Jai Lal Lulla 等用 `gpt-5.2-codex` 测 10 个仓库、124 个 PR，有 `AGENTS.md` 时运行时间均值 162.94 秒→129.91 秒（-20.27%）、中位数 98.57 秒→70.34 秒（-28.64%），输出 Token 均值 5,744.81→4,591.46（-20.08%）、中位数 2,925→2,440（-16.58%）。局限是仅抽查 50 个 PR 做人工合理性检查，没有对全部任务验证功能通过率。
2. **质量与成本研究（ETH Zurich）**：在 SWE-bench Lite 与 CTXbench 上横测 Claude Code（Sonnet-4.5）、Codex（GPT-5.2、GPT-5.1 Mini）与 Qwen Code（Qwen3-30B-Coder）。SWE-bench 自动生成 vs 无文件解决率 -0.5%（p=0.87）、成本 +20%；CTXbench 自动生成 -2%（p=0.37）、成本 +23%；CTXbench 开发者维护 +2.4%（相对无文件 p=0.21 不显著，相对自动生成 p=0.038 显著）、成本最高 +19%。自动生成文件还让两个评测集平均多走 2.45 步和 3.92 步。
3. **成本来源**：按文件长度分组未见长度与单次成本清晰关系；指令写入 `uv` 让平均每任务调用从不足 0.01 次升到 1.6 次，仓库专用工具从不足 0.05 次升到 2.5 次；SWE-bench 上自动生成文件令 GPT-5.2 推理 Token +22%（GPT-5.1 Mini +10%），CTXbench 上开发者手写文件也令 GPT-5.2 推理 Token +20%。
4. **目录概览作用有限**：论文附录图 12 把仓库原有 Markdown、示例代码与 `docs` 目录删除后重跑（因成本未测 Claude Code），自动生成组反而平均带来约 2.7% 解决率提升并超过开发者维护组；作者据此强调模型真正缺的是翻代码查不到的隐性约定。
5. **运行时加载机制**：Codex 从全局配置、项目根目录拼到当前工作目录（每层优先 `AGENTS.override.md`，未受信任仓库跳过），共用默认 32 KiB 的 `project_doc_max_bytes`，超出即按字节截断；中途切目录或改规则只在末尾追加“新提供的指令替换此前所有指令”。Claude Code 在长会话压缩后会把静态文件原样重装，并附带“内容未必与当前任务相关”的隐藏提醒。
6. **模型行为变化与硬边界**：GPT-6.3 Astra 相比 GPT-6.2 Astra，找替代方案的失败率 28.21%→23.67%，但应当停下请示时继续执行的失败率 17.4%→29.3%。作者据此主张红线交给权限、Hook、Sandbox、CI 与不可自改测试。
7. **OpenClaw 规则治理**：根 `AGENTS.md` 对测试只写一句“Run touched tests and targeted types, lint and format checks. PR CI covers broad suites.”；内部写作规范要求 `No incident, no rule.`、每条规则只归最近一层并在同一 PR 删除重复拷贝、根目录用 `wc -m` 卡在 20,000 字符以内、优先写期望行为、每步给可核验完成标准、删掉模型不用提醒也会遵守的句子。
8. **个人规则水土不服**：Peter Steinberger 个人 `AGENTS.MD` 把 `fix ci` 定义为允许拉取、提交、推送并只重跑失败项；作者提醒这是单兵开发机的授权暗号，原样粘贴到多人团队仓库等于把私人钥匙配给全公司，且 Markdown 本身授予不了平台权限。

## 对团队 / 业务的启示

- **把 `AGENTS.md` 当代码资产做定期剪枝**：新增规则时记录它挡住的具体故障（PR/issue/commit 或失败用例编号），模型升级时就能拿旧题回归，而不是凭感觉整份删除或永久保留。
- **规则按归宿分流**：把发版、打包等低频流程从每次必读的手册迁到按需加载的 Skill；风格约束交给 formatter/linter/hook；接口文档放 `docs/` 只留指针；安全与权限红线下沉到 Hook、Sandbox、CI 与审批，不在 Markdown 里许愿。
- **删规则前先建立对照**：固定代码提交、模型版本、推理设置与启动目录，并隔离全局 `~/.codex/AGENTS.md` 和个人 `AGENTS.override.md`，一次只改一条规则；验收条件要在所有对照组保持一致，同时记录耗时、Token、工具调用次数与改动范围，否则容易把题目写清楚的效果误归因给精简规则。
- **控制根文件预算**：在 monorepo 中注意 Codex 的 32 KiB 总桶和多层拼接顺序，避免根手册挤掉子目录约束；若使用 Skills，也要控制安装数量与简介长度，防止简介被截断后模型选错。
- **不适用范围**：文中两篇论文未直接测试 GPT-6.3 与旧模型在同一规则集上的交叉对照，四步法是作者推演；对尚未建立回归测试或旧故障记录缺失的团队，第一步需要先补任务样例与验收标准。

## 局限、争议与待验证

- 第一组研究只验证速度，未全面验证功能通过率；第二组研究成本口径与任务集也不同，二者不能简单合成“有/无 AGENTS.md 哪个更好”的单一结论。
- ETH Zurich 的目录概览实验是在删除原文档后重跑，生成器最初仍读过原文档，作者也承认不能直接套到原本毫无文档的老仓库。
- GPT-6.3 System Card 的数字是作者引用，具体条款需查原文档；模型版本与工具实现（Codex 提交、Claude Code 行为）都会漂移。
- 四步对照法尚未完成跨多代模型实测；OpenClaw 的“20,000 字符”和 Codex 的 32 KiB 是不同的预算口径，不能混用。

## 关联阅读

- 与 agent-engineering 专题 C-037（规则的决策债务与折旧）、C-038（治理从自然语言迁移到系统结构）、C-039（提示词减法的边界）直接相关；本文分别补充了成本机制证据、规则分层归宿与准入/退出实践，以及新模型“该停不停”风险上升的证据。
- 与 ai-coding 专题中关于 Context/Spec/验证闸门的结论（如 Context 只放模型推不出的约束、生成者不能自证）可互相参照：`AGENTS.md` 同样需要独立于生成者的验证与回归证据来决定删留。
