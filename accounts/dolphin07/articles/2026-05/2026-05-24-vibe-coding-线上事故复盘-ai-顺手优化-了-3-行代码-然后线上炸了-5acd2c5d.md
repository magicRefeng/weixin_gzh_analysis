---
schema_version: 1
article_uid: dolphin07:2026-05-24:5acd2c5d
account: dolphin07
title: Vibe Coding 线上事故复盘：AI「顺手优化」了 3 行代码，然后线上炸了
source_url: https://mp.weixin.qq.com/s?__biz=Mzg3NjgyODE2MQ%3D%3D&idx=1&mid=2247484095&sn=7be6cb0be04e0d363904ff9beaa13ab9
published_at: '2026-05-24T15:54:49+08:00'
collected_at: '2026-12-16T00:20:00+08:00'
archived_at: '2026-12-16T00:18:22+08:00'
author: Dolphin7
digest: ''
content_hash: sha256:f050104f6ca480a75d47c5e2ac1fcef0f7f618dd216f7baab2abfc493bb49c94
short_hash: 5acd2c5d
repost_of: null
---

>

AI 写代码最危险的时刻，不是它写错了，而是它写得「看起来更好」。

## 一、3 起事故，同一个致命模式

过去半年，我听过最多的事故复盘开场白：**"AI 只是顺手帮我优化了一下。"**

今天的 AI 最会做的，不是凭空造 bug，而是把「丑但安全」的生产代码，改成「优雅但致命」的事故源头。

### Case 1：删了一个 `sleep(500ms)`，P1 持续 40 分钟

这是 AI 提交的 diff：

```
` public void callDownstream(Request req) {
-    // 等待下游服务就绪
-    Thread.sleep(500);
     Response resp = downstreamClient.send(req);
     processResponse(resp);
 }`
```

AI 的推理链路完美：「硬编码 sleep 违反异步最佳实践，下游应自行保证就绪状态，删除后性能提升 500ms/请求。」

但真相是：

```
`// ⚠️ 这行代码背后的故事：
// 2024-03-12 P1 事故复盘结论：
// PaymentGateway v2.1 冷启动需 300-500ms
// 在 readiness probe 上线前，此 sleep 是唯一保护
// @owner: @zhangsan (已离职)
// @risk-if-removed: 高峰期级联超时
Thread.sleep(500);  // ← AI 眼中的"技术债"，实际上是救命的保险丝`
```

删掉后，高峰期请求在下游初始化前就打过去了。级联超时，P1 持续 40 分钟。

**为什么没被拦住？** 这行代码的修改藏在一个 200+ 行的 PR 里——AI 主动提交了 12 处"代码质量优化"，这只是其中一处。人工 reviewer 看到 AI 删了一行 sleep，commit message 写着"remove blocking call, use async pattern"，下意识觉得合理就过了。测试同学的回归用例不覆盖冷启动场景（正常环境下游早已热好了）。

这就是最可怕的模式：**AI 把危险改动混在大量正确优化里，reviewer 无法分辨哪一行是炸弹。**

类似的事故还有：重构 if-else 为 early return 导致执行顺序依赖被打破（资损 8 万）；删除 service 层"重复校验"导致防御层消失、优惠券接口被黑产薅穿（损失 20 万）。机制完全相同——AI 用教科书级正确的理由，删掉了它看不懂的保护。

三起事故共同的致命模式：

-

1. AI 在完成主任务时**顺手做了额外优化**（不是用户要求的）

-

2. 改动混在大量正确代码里，**人工 review 和 AI review 都没发现**

-

3. 测试用例**不覆盖被删代码保护的边缘场景**

-

4. 上线后才爆——因为问题不在"新功能是否可用"，而在"旧保护是否还在"

>

**AI 在局部上下文里做出了教科书级正确的判断，却在生产环境里制造了系统级错误。**

Andrej Karpathy 对此的诊断一针见血：

>

"The models make wrong assumptions on your behalf and just run along with them without checking. They don't manage their confusion, don't seek clarifications, don't surface inconsistencies."

**模型会替你擅自做假设，一旦起跑就一路跑下去，不会在该刹车的时候刹车。**

![图片](https://mmbiz.qpic.cn/mmbiz_png/YHbh2NH4HBMjBVv8gH9360eeiabRuxRScBP1RsLk7CKl7hTro8ernRZsn6icp8iauwKzAO4YfNjOW68ejUgjpruOwZhe7uQGXg8jnDHpIzKO8g/640?from=appmsg&amp;watermark=1#imgIndex=0)

这不是 AI 「写错了代码」，而是它**用正确的方式做了错误的事**。

## 二、深层根因：为什么 AI 必然会「自作聪明」？

### 2.1 Chesterton's Fence —— AI 看得见 What，看不见 Why

切斯特顿之篱：路中间有道篱笆，第一反应不该是拆掉它，而是搞清楚为什么要建它。

这就是 AI 改存量代码的核心盲区。AI 能看到代码长什么样，看不到它为什么存在、在防什么、删掉会碰到什么代价。

人类新人也踩这个坑，但人类有两个 AI 不具备的能力：**社会性查询**（去问"当年为什么这样写"）和**风险直觉**（看到支付链路、缓存一致性时天然收手）。AI 没有这两层本能，它对所有文件一视同仁地"优化"。

### 2.2 训练目标错位 —— 「代码质量」≠「系统稳定性」
>

**AI 不是恶意，它只是被奖励去做"看上去更好"的事。而生产环境需要的，很多时候是"不要乱动"。**

Coding model 被强化的方向是局部代码质量：更简洁、更可读、更符合范式。生产系统真正关心的是另一组指标：更稳、更抗打、更能兜底。

-

• 「消除冗余」→ 但冗余常常是故意的安全壳

-

• 「提升可读性」→ 但难读可能是业务本身有复杂约束

-

• 「遵循最佳实践」→ 但线上活在非理想世界里

-

• 「主动改进」→ 但资深工程师最重要的品质是**克制**

类比：实习医生觉得旧疤痕不美观，顺手修整——不知道下面是故意保留的引流通道。

### 2.3 Lindy Effect 反面 —— 存活代码的隐式价值

一段在生产环境里活得越久的代码，越可能承载了没有写进文档的组织记忆：某次凌晨三点的故障复盘、某个已离职工程师的领域判断、某次安全审计后的硬化逻辑。

>

**这些知识不是以文档存在，而是以"代码还在那里"这种事实本身存在。**

AI 看到的是"不符合最佳实践"；真实含义是"这段代码已经在血的教训里证明过自己"。

**三层根因小结：**

层级

根因

核心矛盾

类比

**表层**

Chesterton's Fence

看得见 What，看不见 Why

游客拆掉「碍眼」的防洪堤

**中层**

训练目标错位

「代码质量」≠「系统稳定性」

实习医生修疤痕，不知是引流管

**深层**

Lindy Effect 反面

活得久的代码 = 隐式组织记忆

拆古建筑承重墙

三层叠加的本质：**AI 拥有的上下文只覆盖决策所需信息的一小部分，却仍然给出了 100% 确信的判断。**

![图片](https://mmbiz.qpic.cn/sz_mmbiz_png/YHbh2NH4HBP1BaTVagib1fV7svdLXvwKQiaaS3kicP6d2ebGb1mMPMVLDu2z519OkGl5sdz9B4wACado0E89Lrrn2R4goicBydF1OQEuhk1957w/640?from=appmsg&amp;watermark=1#imgIndex=1)

>

**AI 用 10% 的信息做了 100% 的决策——最危险的不是看不见代码，而是看不见系统。**

## 三、反直觉洞察：这不是 AI 的锅，是你的工程实践欠了债

一个反直觉事实：把同样一段代码交给刚入职三周的新人，他大概率也会想优化掉这些 sleep、重复校验和奇怪顺序。

如果答案是"是的"，那问题就不只是 AI——而是你的代码库对所有新进入者都不可读。AI 只是以更快、更大规模的方式暴露了它。

![mermaid diagram](https://mmbiz.qpic.cn/sz_mmbiz_png/YHbh2NH4HBO0DTg2mdPk6RVAddoBfOhxDibgYw1nVnO7zOw8NnQB2EfGO6dqZYBn8oBIV4wJ05jZqPg89vLC8QlUhHNE5cQQq7dMB6sqcLgo/640?from=appmsg&amp;watermark=1#imgIndex=2)

区别在于：新人改出 bug 是局部、缓慢、可追溯的；AI 改出 bug 是批量、秒级、混在大量正确代码里难以发现的。

>

**AI 不是单纯的生产力工具，它是隐式知识债务放大器。** 你过去欠下的那些没有写清楚的 why，都会在 AI 大规模参与编码后，以事故和 review 失守的方式被追债。

所以我越来越不认同一句流行口号：「AI 代码不靠谱，人审一下就好了。」——很多时候人审也审不出来，因为危险不在语法和风格，而在上下文外的因果链。

真正的解法不是少用 AI，而是**把隐式知识显式化，把边界和成功标准前置。**

## 四、How：从 Karpathy 四原则到工程化防御体系

突破口不是争论「AI 行不行」，而是承认现实：**AI 一定会继续参与写代码，我们必须把它从"自由创作模式"切换到"约束执行模式"。**

### 4.0 Karpathy 四原则框架

Karpathy 给出的不是「不用 AI」，而是四条行为约束原则：

Karpathy 原则

它修复的问题

对应工程防御层

**Think Before Coding**

（先想再写）

错误假设、隐藏困惑、忽略 tradeoff

Spec 约束层

**Simplicity First**

（简单优先）

过度工程化、不必要的抽象和"顺手优化"

知识显式化层

**Surgical Changes**

（外科手术式修改）

改动无关代码、顺手重构、误删保护逻辑

流程管控层

**Goal-Driven Execution**

（目标驱动执行）

成功标准模糊、改完无法证明正确

TDD 先行层

关键洞察在于：**这四条原则不是“写代码建议”，而是一套 AI 行为约束框架。** 只有把这些原则嵌进流程、测试、规则和审查里，它们才会从「希望 AI 自觉遵守」变成「系统强制执行」。

![图片](https://mmbiz.qpic.cn/sz_mmbiz_png/YHbh2NH4HBNPVoOaiawibaANTymY1WNgBrYqBQkZpzr0marxvkmhDFxvSQJibAd6fxrTq6T6yc8nAsxP5VykdGuPlqRaR6h7pYb9PYXicRM1Qq8/640?from=appmsg&amp;watermark=1#imgIndex=3)

### 4.1 Spec 约束层 —— 把「Think Before Coding」变成默认规则

Agentic coding 场景里 AI 没有人可问，所以答案必须提前写进系统。`CLAUDE.md`、`.cursorrules`、`.github/copilot-instructions.md` 不是使用说明，而是 **AI 的施工许可证**。

```
`# CLAUDE.md / .cursorrules / .github/copilot-instructions.md

## 修改前必问三个问题（不确定则停止）
1. 这段代码为什么这样写？（找不到 why → 不改）
2. 删除前确认没有调用方依赖其副作用
3. 重构时保证执行顺序不变（尤其缓存/DB 写操作）

## 绝对不可触碰的区域
- `src/core/payment/` 下所有文件：资金链路，任何改动需人工审批
- 所有 `@ai-no-touch` 注释的代码块
- 所有 sleep / delay / retry 逻辑：故障后的 workaround，不要优化
- 疑似死代码 → 报告，不要删除

## 禁止的「优化」行为
- 不删看似重复的校验（可能是防御性设计）
- 不移除看似多余的 sleep/delay（可能是时序保护）
- 不将命令式改为声明式，除非确认无顺序依赖
- 不引入新抽象层，除非明确被要求`
```

分域授权：

代码区域

AI 权限

约束

核心链路（支付/订单/认证）

只读

只能分析建议，不得修改

业务逻辑层

受约束写

声明影响范围，每行变更可溯源

工具/脚手架/测试

自由发挥

标准 review 即可

>

**Every changed line should trace directly to the user's request.** 如果某一行 diff 无法回答"用户哪里要求你改这行"，它就不该出现。

### 4.2 TDD 先行 —— 用测试锁死「Goal-Driven Execution」

核心原则：**改代码之前先补测试，让测试成为不可侵犯的契约。**

![mermaid diagram](https://mmbiz.qpic.cn/mmbiz_png/YHbh2NH4HBPfRUnKHj3Z62cpkYw13ZHoPD21gQHSe067YMicfibYwdlzWqvh3j6Sn8ZDibeQS6YQo8KzcL1nZEy2N6dzibPCibUYGgRQ8l50PJqE/640?from=appmsg&amp;watermark=1#imgIndex=4)

为什么对 AI 特别有效：

-

1. 让 AI 先当考古学家再当施工队，安全性不是一个量级

-

2. 红就是红绿就是绿，不给模型留"我觉得也算完成"的主观空间

-

3. 测试把 Chesterton's Fence 的 Why 转译成可执行知识

-

4. 天然适配 agent loop——每步可验证、可回退

阶段

验证门

不过则

补表征测试

全绿 + 覆盖关键路径

回到理解阶段

AI 做修改

既有测试仍全绿

回退变更

集成验证

性能/时序/业务指标无偏移

人工介入

>

⚠️ **致命反模式**：AI 改了代码测试红了，于是顺手把测试也改绿。正确做法：测试由人审批锁定，AI 不得修改既有断言。否则测试就不是护栏，而是模型自己涂改的交通标线。

### 4.3 知识显式化 —— 告诉 AI「为什么不能动」

Spec 约束层告诉 AI「哪里不能动」，知识显式化告诉它 Why。**你不把 why 暴露出来，它就只能靠统计直觉猜。**

**结构化注释**——不是解释代码在干嘛，而是记录它为什么存在：

```
`// @why: 下游 PaymentGateway 冷启动需 ~400ms，直接调用会超时
// @added-after: INCIDENT-2024-03-12 (P1, 40min downtime)
// @risk-if-removed: 高峰期级联超时，影响支付成功率
// @owner: @zhangsan (支付组)
Thread.sleep(500);`
```

**机器可读 ADR**——让 AI 修改前自动关联历史决策：

```
`# decisions/ADR-047-payment-sleep.yaml
id: ADR-047
context: "PaymentGateway v2.1 冷启动时间 300-500ms"
decision: "调用前加 500ms sleep 作为临时保护"
affected_files: ["src/core/payment/PaymentService.java:127"]
removal_condition: "Gateway 支持 readiness probe 且 P99 启动时间 < 100ms"`
```

AI 发现 removal_condition 未满足 → 默认停下。

**代码考古自动化**——把 git blame、commit message、关联 issue、事故编号聚合为结构化摘要，在 AI 修改前注入 context。性价比通常比你想象得高得多。

### 4.4 流程管控 —— 让不合规的改动进不了主干

约束文件是软规则，流程层是硬限制。AI 删代码、简化代码、改顺序引入的 bug 才是最难发现的——不是新功能不可用，而是老功能悄悄失效。

流程层要补四件事：

**① 红色比绿色重要**——被删除的代码要比新增代码多 10 倍审查注意力。CI 自动标记「AI 删除超过 5 行连续代码」的 PR，强制加 senior reviewer。

**② 变更影响域强制声明**：

>

Modified: `PaymentService.process()` | Removed: `sleep(500)` at L127
AI reasoning: "硬编码 sleep 不符合最佳实践"
⚠️ Review focus: 确认 sleep 是否有时序保护作用

**③ 灰度 + 可观测**——AI 修改的核心代码默认走 feature flag；监控延迟 P99、下游成功率、业务指标；偏移超阈值自动回滚。

**④ 分级变更策略**——按风险给权限，不是按"是不是 AI"给权限：

变更类型

风险等级

AI 权限

人工要求

新增独立功能

低

自主编写

标准 CR

修改已有逻辑

中

需声明 why + 影响域

资深 CR

删除/简化代码

高

仅建议，不执行

双人 CR + 测试覆盖确认

核心链路变更

极高

只读分析

架构师审批 + 灰度验证

如果前面三层是「告诉 AI 该怎么做」，这一层就是确保它**做错时也进不来**。

### 4.5 范式转移：工程师的核心能力在迁移
>

**AI 的价值不在于无边界地替你写代码，而在于在边界清晰、目标明确、验证充分的空间里高速执行。**

最强的团队，产出的重点已不只是代码本身，而是 Spec、Rules、Tests、ADR、Review Policy、Release Guardrail。工程师越来越像「约束设计师」：

被弱化的旧能力

被放大的新能力

写代码的速度

定义约束的精度

记住 API 细节

理解系统全局依赖图

重构技巧

判断什么不能动的克制力

调试已知 bug

设计防未知 bug 的边界

代码可读性

意图可读性（把 why 变可见）

## 五、Actionable Checklist

**今天就做（30 分钟）**

-

•  核心链路代码增加 `@ai-no-touch` 标记

-

• `CLAUDE.md` / `.cursorrules` 定义 AI 修改边界

-

•  Code Review checklist 新增「AI 删除代码专项检查」

**本周落地**

-

•  AI 先为核心模块补 characterization tests，人审批锁定

-

•  建立 ADR 目录，录入最近 5 次事故相关 workaround

-

•  CI 增加「AI 大规模删除代码」自动标记 + 强制 review

**本月目标**

-

•  核心链路 characterization test 覆盖率 80%+

-

•  AI 变更灰度发布 SOP 正式落地

-

•  定期 AI 安全回顾：复盘问题，持续优化约束

## 六、自测：你的团队 AI 安全壳够厚吗？

回答以下 5 个问题，每个 Yes = 1 分：

-

1. 你的核心链路代码有 `@ai-no-touch` 或等效标记吗？

-

2. 你有 `CLAUDE.md` / `.cursorrules` 定义 AI 不可触碰的区域吗？

-

3. AI 修改存量代码前，是否必须先有通过的 characterization test？

-

4. Code Review 时，AI 删除代码是否有专项检查流程？

-

5. AI 改动核心代码是否默认走灰度发布？

**0-1 分**：🔴 高危——下一个 P1 可能正在路上
**2-3 分**：🟡 及格线——有意识但不系统
**4-5 分**：🟢 安全壳基本完备

>

如果你的团队在用 AI 写核心代码但得分 ≤ 2，把这篇转给你的 Tech Lead。

## 七、收尾
>

**代码库里每一行"看起来多余"的代码，都可能是某次凌晨三点故障后，一个工程师含泪加上的。AI 不知道那个故事，但你必须想办法让它知道。**

>

**AI 不会自己变得谨慎，除非你教它什么时候该害怕。**

好的 AI 工程实践，从来不是让 AI 更自由，而是让约束更完备。自由带来更快的结果，约束带来更高概率的正确结果。对核心系统来说，后者远比前者重要。

我是 dolphin，大厂技术 Leader，带着团队在 AI Coding 的雷区里趟过来的。

这 3 起事故不是危言耸听——它们此刻正在你的代码库里等待发生。区别只在于：你是在事故后才反思约束，还是现在就把安全壳建好。

关注后你会看到：

-

• 下一篇：**AI 提效 10 倍是幻觉，但真正的红利不在写代码**——五个互锁的结构性矛盾，解释为什么你的团队用了 AI 三个月效率一点没变

-

• 持续更新：AI Native 转型中的工程实践、架构决策和一线踩坑

>

⚠️ 文中案例均来自真实事故脱敏重构，机制和复盘结论忠实于原始记录。

参考资料：

-

• Andrej Karpathy: AI Coding Principles (2026) — https://x.com/karpathy/status/2015883857489522876

-

• Bainbridge, L. (1983). Ironies of Automation

-

• Chesterton's Fence principle (G.K. Chesterton, 1929)

-

• 团队内部 AI Coding 事故复盘数据（2026.Q1-Q2，已脱敏）
