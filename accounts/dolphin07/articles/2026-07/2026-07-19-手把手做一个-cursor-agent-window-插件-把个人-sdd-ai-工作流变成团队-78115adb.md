---
schema_version: 1
article_uid: dolphin07:2026-07-19:78115adb
account: dolphin07
title: 手把手做一个 Cursor Agent Window 插件：把个人 SDD AI 工作流变成团队默认能力
source_url: https://mp.weixin.qq.com/s?__biz=Mzg3NjgyODE2MQ%3D%3D&idx=1&mid=2247484294&sn=72fa165672bbdae094032156f6593a5f
published_at: '2026-07-19T10:15:17+08:00'
collected_at: '2026-12-16T00:10:00+08:00'
archived_at: '2026-12-16T00:04:53+08:00'
author: Dolphin7
digest: ''
content_hash: sha256:ab7fb6f804c4939f65ae539fcb2c594a92140aeabb8677e5e73c7fb27b817e83
short_hash: 78115adb
repost_of: null
---

个人用 AI 提效，靠的是好 Prompt 和好 Skill。团队用 AI 想提效，把这些发给更多人，通常没用。

原因不复杂：个人提效抬高的是**能力上限**，团队交付由**行为下限**决定。同一个需求交给十个人，决定质量的不是最强那次，而是最差那次——有人先写 Spec，有人直接改代码；有人认真验证，有人看到测试变绿就收工。知识可以复制，行为只能靠**环境**收敛。

在 Cursor 里，能承载“默认环境 + 硬边界”的东西，不是又一个 Skill，而是 Agent Window 插件。这篇讲清楚：它由什么组成、怎么从零搭一个、MCP server 怎么写、完成门禁怎么做、怎么本地装上验证。示例来自我自己在用的插件 Lattice Studio，代码可直接套。

![图片](https://mmbiz.qpic.cn/mmbiz_png/YHbh2NH4HBOGnNglPpOfdHwnOGSXM7eV67blqKXldAtibN8XOvTq0MUVPaU5hVfFuqz2qJwFrolS4RCshbWYNn0rmW8a1foypRQPMsQ6YamI/640?from=appmsg&amp;watermark=1#imgIndex=0)

## 一、插件由六类组件构成，每类锁一种不确定性

Cursor Agent Window 插件（截至 2026 年 7 月官方定义）是一个可分发的能力包，把下面六类东西打成一个版本化整体，一起安装、一起升级。它改变的不是编辑器界面（那是 VS Code 扩展），而是 Agent 的工作环境。

组件锁住的不确定性形态触发方式RulesAgent 会不会主动进入流程`rules/*.mdc`命中条件自动生效Commands用户入口是否稳定`commands/*.md``/命令` 显式触发Skills方法知识是否可复用`skills/<name>/SKILL.md`模型按需加载或 `/skill`Subagents评审是否独立`agents/*.md`主 Agent 委派Hooks边界是否确定性可控`hooks/hooks.json` + 脚本生命周期事件MCP Server能否读写真实工具和状态`mcp.json` + server 进程工具调用

选型判断可以很直接：想让 Agent 默认这么做，用 Rule；想给一个 `/入口`，用 Command；方法复杂、要带脚本和参考，用 Skill；要独立视角复核，用 Subagent；要在执行边界上确定性地拦，用 Hook；要连本地 runtime 或外部系统，用 MCP。

>

Skill 是知识模块，插件是环境交付单元。团队要分发的，是后者。

## 二、最小骨架：一个目录加一个 manifest

插件的根目录长这样，用到哪层建哪层，不必凑齐：

```
`lattice-studio/
├── .cursor-plugin/
│   └── plugin.json        # 唯一必需
├── rules/                 # 自动介入
├── commands/              # 用户入口
├── skills/                # 方法知识
├── agents/                # 只读评审
├── hooks/hooks.json       # 生命周期边界
├── mcp.json               # MCP server 声明
└── scripts/               # server / 工具脚本`
```

`plugin.json` 只有 `name` 是硬性要求，其余按需声明。目录字段用相对路径字符串：

```
`{
  "name": "lattice-studio",
  "displayName": "Lattice Studio",
  "version": "0.2.0",
  "description": "把 SDD 流程装进 Agent Window 的团队控制面",
  "author": { "name": "dolphin" },
  "minCursorVersion": "1.7.0",
  "rules": "./rules/",
  "commands": "./commands/",
  "skills": "./skills/",
  "agents": "./agents/",
  "hooks": "./hooks/hooks.json",
  "mcpServers": "./mcp.json"
}`
```

## 三、Rules：让流程自动介入，而不是等人想起

Rule 是 Agent 的常驻上下文。它最大的价值是**不依赖用户主动想起某个 Skill**：一进入符合条件的仓库，行为就默认发生。

`rules/lattice-detect.mdc`，注意 frontmatter 里的 `alwaysApply`：

```
`---
description: 识别 Lattice 项目并进入统一流程
alwaysApply: true
---

当仓库包含 `lattice/manifest.yaml` 时，把 Lattice runtime 当作流程和证据的事实源：

- 非平凡任务先调用 `lattice_status`，再调用 `lattice_continue`，只执行 runtime 返回的下一步。
- 完成前必须调用 `lattice_completion_gate`；`cannot_verify` 一律视为未通过。
- 不在插件里重算阶段、门禁或指标。`
```

一句话记住 Rule 的边界：它是喂给模型的**引导**，是概率性的。真正的硬约束，靠后面的 Hook 和门禁。

## 四、Commands：把复杂流程收敛成几个业务动词

Command 本质是一段可复用的 Agent 提示，用 `/名字` 触发。团队入口越少越好——让开发者只记业务阶段，不记内部状态机。

`commands/lattice.md`：

```
`---
name: lattice
description: PrismSpec 工作流入口，用法 /lattice <spec-id> <spec|plan|implement|quality|done>
---

按用户给的阶段执行：
1. 先 `lattice_status`，再 `lattice_continue`（带 cwd 和 spec_id）。
2. 只执行与当前 runtime 状态兼容的阶段。
3. 运行该阶段的门禁后再报告结果，列出改动产物、证据路径和阻塞项。`
```

这样开发者日常只有五个动词：

```
`/lattice <id> spec        写 / 修规格
/lattice <id> plan        从 Spec 生成 / 修计划
/lattice <id> implement   做下一个未完成任务
/lattice <id> quality     先 Review 再验证
/lattice <id> done        过完成门禁再收工`
```

## 五、MCP Server：插件和真实状态之间的结构化桥

这是最有技术含量、也最容易被忽略的一层。Rule 和 Command 都只能“说”，MCP 能“做”——它把 Agent 接到真实工具和状态上，并返回**结构化 JSON**，让 Agent 不用从一段 shell 日志里猜阶段。

先声明。`mcp.json`：

```
`{
  "mcpServers": {
    "lattice": { "command": "node", "args": ["scripts/mcp-server.mjs"] }
  }
}`
```

MCP server 是一个 stdio 上的 JSON-RPC 2.0 进程，最少实现三个方法：`initialize`、`tools/list`、`tools/call`。一个可直接跑的最小骨架：

```
`// scripts/mcp-server.mjs
import readline from "node:readline";

const tools = [{
  name: "lattice_status",
  description: "返回当前 Lattice 项目的阶段、下一步和证据可用性。",
  inputSchema: {
    type: "object",
    properties: { cwd: { type: "string" } },
    required: ["cwd"],
    additionalProperties: false
  }
}];

const rl = readline.createInterface({ input: process.stdin });
rl.on("line", (line) => {
  if (!line.trim()) return;
  const msg = JSON.parse(line);
  if (msg.method =** "initialize") {
    reply(msg.id, {
      protocolVersion: "2024-11-05",
      capabilities: { tools: {} },
      serverInfo: { name: "lattice-studio", version: "0.2.0" }
    });
  } else if (msg.method **= "tools/list") {
    reply(msg.id, { tools });
  } else if (msg.method === "tools/call") {
    const result = runTool(msg.params.name, msg.params.arguments || {});
    reply(msg.id, {
      content: [{ type: "text", text: JSON.stringify(result) }],
      isError: !result.ok
    });
  }
});

function reply(id, result) {
  process.stdout.write(JSON.stringify({ jsonrpc: "2.0", id, result }) + "\n");
}

function runTool(name, args) {
  // 真正干活的地方：读取仓库状态、跑 runtime 脚本、返回结构化结果
  // 这里应调用 repo-local runtime，而不是自己重算阶段
  return { ok: true, tool: name, cwd: args.cwd, stage: "implementation" };
}`
```

设计要点只有一条：**MCP 返回结构化结果，不返回让 Agent 二次解析的自然语言。** 我后来把最常用的路由收敛成一个 `lattice_continue`，直接把 runtime 已经算好的信息交出去：

```
`{
  "stage": "implementation",
  "allowed_operations": ["verify"],
  "blocked_operations": ["done"],
  "blockers": ["verify.md"],
  "artifacts": { "plan": "lattice/specs/demo/plan.md" }
}`
```

早期 Agent 要自己把 status 和 guide 拼起来再理解，单人没问题；团队规模下，每一次“自行理解”都是一次新方差。让 runtime 把话说死，Agent 就少猜一次。

>

团队流程最该复用的不是 Prompt，是协议：相同输入、相同状态、相同允许动作、相同证据格式。

## 六、Hooks 与完成门禁：把“建议”变成“硬边界”

团队规范失效，多数不是没人知道，而是规范停在建议层。Rule 说“完成前必须验证”，大多数时候有效，但任务一长、用户一催，就容易滑成一句很像完成的话：

>

已完成实现，并补充了相关测试。

“补充了测试”和“测试已在当前代码上真实跑通”，是两件事。团队里最贵的返工，常藏在这条缝里。

Hook 是唯一能在执行边界上做确定性动作的组件。`hooks/hooks.json`（Cursor hooks v1）：

```
`{
  "version": 1,
  "hooks": {
    "beforeSubmit": [
      { "command": "node scripts/gate-hook.mjs" }
    ]
  }
}`
```

真正的门禁逻辑，我放在两个 MCP 动作里，把“完成”从一句话拆成两个必须发生的动作：

- 1. `lattice_run_pipeline`：跑仓库定义的真实验证，把结果写进 `lattice/state/eval-runs/`；
- 2. `lattice_completion_gate`：检查最新证据是否存在、是否 pass、是否过期、当前阶段是否允许收工。

配一个策略开关，团队按成熟度选：

模式缺证据时的行为适用阶段`advisory`只警告，允许说明残余风险试点、观察期`audit-only`必须写明 override 原因并留痕推广期`enforced`直接阻断，直到修好成熟项目

它不保证软件绝对正确——验证只覆盖被定义的检查。但它完成了一次性质转变：

>

把“Agent 说自己做完了”，变成“仓库里存在一份可被审查的完成证据”。

## 七、一条硬规矩：插件可以厚，事实源只能有一个

搭这类控制面，最容易踩的坑是把流程逻辑重写进插件，让它自己算阶段、自己判门禁。短期最省事，长期一定出两个打架的事实源：runtime 认为还在实现，插件按自己的文件判断已允许收工；runtime 更新了门禁，旧插件还在跑上一版规则。

所以责任要划死：

![mermaid diagram](https://mmbiz.qpic.cn/sz_mmbiz_png/YHbh2NH4HBPgmqft34I9c3q6y7S55fCrzZMjkApvI4QPh7vvGO7Fru5cj6FPFamAtxLhL5gicQwnvE0zGJe4tvyXmkDXqSRguicZ4o9XAhXbs/640?from=appmsg&amp;watermark=1#imgIndex=1)

插件负责把方法带到每个人面前，runtime 负责说这件事到底做没做完。Canvas、Command、CI 都只读同一个事实源，就不会互相打架。

## 八、本地安装与验证：不重启不生效

开发期把插件装进本地目录，Cursor 只识别这个路径：

```
`cp -r . ~/.cursor/plugins/local/lattice-studio`
```

有两点容易漏：Cursor 当前加载要求 MCP 用绝对路径，安装脚本里要把 `mcp.json` 的 `args` 改成 `~/.cursor/plugins/local/lattice-studio/scripts/mcp-server.mjs`；改完必须重启 Cursor 才生效。

装完别急着在对话里试。先在命令行把 MCP server 冒烟一遍，比在 Agent 里反复试快得多：

```
`printf '%s\n%s\n' \
  '{"jsonrpc":"2.0","id":1,"method":"initialize","params":{}}' \
  '{"jsonrpc":"2.0","id":2,"method":"tools/list","params":{}}' \
  | node scripts/mcp-server.mjs`
```

能看到 `serverInfo` 和 `tools` 列表，说明协议层通了。上线前值得逐条确认的，不只是“能不能显示”：

- • 各组件是否被自动发现（`plugin.json` 路径、frontmatter 是否合法）；
- • Rule 触发范围是否精确，会不会误伤非目标仓库；
- • Command 与 Subagent 的 `/名字` 是否冲突；
- • Hook 的失败策略和超时（默认 fail-open，安全场景要显式 fail-closed）；
- • MCP 的入参校验、审批和禁用行为；
- • 本地、Agent Window、CLI、Cloud Agent 之间的能力差异——Cloud Agent 不读本地 `~/.cursor/hooks.json`，也不继承本地会话 MCP。

## 九、别把安装量当成效果

最后一句冷水。插件装好，顶多证明团队有了统一入口，不等于真的提效。安装量、Skill 调用次数、AI 生成代码行数都是虚荣指标。

真正该盯的，是行为有没有留下可信证据：多少任务有完整 Spec 和 Plan，多少留下 Review 和验证记录，首次验证通过率有没有变化，门禁被绕过多少次，返工和交付周期是否真的下降。为此可以让每个任务关联一个 Work Item，把 Spec、Plan、验证和结果挂在一起——但要让入口只负责把证据带进来，runtime 负责产生记录，度量交给独立视图。生产数据的工具，不该同时负责解释数据。

个人 AI Coding 的竞争，是谁更会用模型。团队 AI Coding 的竞争，是谁能更早把“高手的例外”做成“所有人的默认”。一个 Skill 做不到这件事，一个装进默认环境、带硬边界的插件可以。

本文对 Cursor 插件、Hooks、MCP、Cloud Agent 差异的描述基于 2026 年 7 月官方文档；示例插件 Lattice Studio 的产品边界以当前本地已实现能力为准。
