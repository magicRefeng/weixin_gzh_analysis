---
schema_version: 1
article_uid: dolphin07:2026-12-20:c86eeb06
account: dolphin07
title: 企业级 Spec Coding：从个体 AI 提效到组织工程能力
source_url: https://mp.weixin.qq.com/s/3CyRNXJgI57zGwHJ4zhzRQ
published_at: '2026-12-20T18:15:23+08:00'
collected_at: '2026-12-21T10:28:40+08:00'
archived_at: '2026-12-21T10:28:49+08:00'
author: Dolphin7
digest: 代码写得越快，技术债也可能滚得越快。为什么同样用上 AI，有的团队越做越轻松，有的团队却越来越依赖骨干救火？从 Vibe Coding 到 Coding Harness，聊聊我们踩过的五个坑，以及怎样把个人经验变成团队能力。
content_hash: sha256:7f0d084e0848439e4dc0e4a876e2155e7bf239d134da638b48f0a52ebbd39efa
short_hash: c86eeb06
repost_of: null
---

AI 越强，企业越需要重新思考技术管理。

2026 年，我从 Vibe Coding、Spec Coding 一路实践到 Coding Harness。一个越来越反常识的发现是：**AI Coding 对企业技术管理能力的要求，不是降低了，而是提高了。**

过去，程序员的编码速度既限制了产能，也限制了制造技术债的速度。现在，一个人可以同时委托多个 Agent。生产能力成倍放大，但企业的架构治理、业务理解和质量保障能力并不会同步增长。

如果继续以过去的方式管理今天的生产力，AI 带来的可能不只是效率红利，还有更快累积的技术债。这是我研究企业级 Spec Coding 的出发点。

## 01 生产主体变了，技术管理必须升级
![AI Coding 正在放大工程价值的长期差距](https://mmbiz.qpic.cn/sz_mmbiz_png/YHbh2NH4HBOeN5Yib54Dy5ITOwDvnOneJoSBrJU3662sLhIZMo5J84P8JdEhkYydNVpTHaQ82buZ8Sd3TqOMHg4bXz3UdRvFNxjmkEUGpna0/640?from=appmsg)

代码有一个容易被忽略的双重属性：它既是本次智能生产的结果，也是下一次智能生产的输入。清晰的架构、正确的抽象和可靠的测试，会降低后续 Agent 的理解与验证成本；反之，混乱的代码会不断污染未来的上下文。

**AI 不仅放大生产力，也放大工程价值的长期差距。今天的工程质量，决定了明天的智能生产效率。** 这是一种正负双向的工程复利。

![生产主体变了，技术管理机制也必须升级](https://mmbiz.qpic.cn/sz_mmbiz_png/YHbh2NH4HBN3lh1RjRgldtzbrZIJ80ahb4vPBsvPbR9oaibBicaJQNYrW5UzYIlTEpGSiaaO11wX9xAUtqlyf89SiaQjSlTYk2iaibaarl6GMc93o/640?from=appmsg)

过去，企业通过培养人来传递业务知识、架构原则与质量意识。当人逐渐从执行者变成任务委托者，这条管理传导链路就出现了断层。

广义 Spec 的本质不是生成一份更完整的需求文档，而是**将原本依附于人的技术管理能力，转化为智能可以消费、执行和验证的工程契约。**

## 02 企业级 Spec Coding：治理边界，开放过程
![企业级 Spec Coding 工程体系](https://mmbiz.qpic.cn/sz_mmbiz_png/YHbh2NH4HBPiawsSkqlo4iaXOLkIWFKBROr5ek3haGngELcrXqJQLsmVzjHQXmElulgkk9kibX4NDicuyibiaBQSibpqhJhwpA8oJ3Ag6ChqjTapoc/640?from=appmsg)

企业不必重新造一个 Coding Agent。真正需要建设的是企业工程能力与通用智能之间的连接机制：输入明确，过程开放，结果可验证。

这也是四项工程机制的共同设计原则：把组织经验转译为资产，按任务装配，让智能在工程边界内自主求解，并以独立证据保障交付。

### 规约转译：知识不等于工程能力
![规约转译：从文档转换到工程语义重构](https://mmbiz.qpic.cn/mmbiz_png/YHbh2NH4HBMWGH6KYGrvtxahQoNlM2OfY8Ehm5h9aXRiab9IYXkq0svtUQpsia0GarHGdSyeOJ3zVckxWXUpYqvmfwpTkJTLciaxUzzZtdwaIA/640?from=appmsg)

企业最有价值的知识，往往不在 Wiki 里，而在专家为什么这样决策的过程中。以通用支付场景为例，“接口必须幂等”只是原则；幂等键如何选择、并发如何处理、哪些例外被允许，才是可执行的工程语义。

因此，**规约转译不是文档转换，而是工程语义重构。** 需要让专家与 Agent 共同澄清规则、方法和适用边界，并建立可检验的约束。

### 规约管理：统一机制，而非统一一切
![规约管理：统一工程机制，差异化研发规约](https://mmbiz.qpic.cn/sz_mmbiz_png/YHbh2NH4HBNPicRUQk0VzBN7Us4I3sNM3ibrial5gdHziaibLuqLibFTVJpGPvTRk5davMzxOjibsXMibriasZ0PXIQeNVH6yOiaKdIia3hKEE5R356DaA/640?from=appmsg)

不同团队的技术栈与风险模型天然不同。企业需要统一的是资产协议、版本治理和消费机制，而不是所有研发规范。让领域团队通过 Git 自主维护资产，再按任务装配，才能兼顾组织级复用与业务差异。

### 规约执行：沉淀 Context，开放 Harness
![规约执行：建设企业 Context，复用原生 Harness](https://mmbiz.qpic.cn/mmbiz_png/YHbh2NH4HBMoCx99SmhzuyiabTwS5qUur1o3c0M3pqHVmgEnpNeeQZhb542Gu3MlAPzNCbRXlpm3mibiaGQCycnTOcnc9O7I4ziavXl6Be9yDEc/640?from=appmsg)

建设 Harness 时，我一直在反思：今天投入数月解决的执行问题，会不会在下一次模型升级后变得不再重要？

**不要把企业的长期竞争力，建立在弥补模型的短期能力缺陷之上。** 企业更值得投入的是独有的 Context，同时保持底座开放，复用原生 Agent 的持续进化。这就是水涨船高模型。

![开放式 SDD：研发方法可插拔，智能执行保持开放](https://mmbiz.qpic.cn/mmbiz_png/YHbh2NH4HBO94l1WlteI2icZKAibCwwbgDncwcomQsNDAHuHcH0bnvOUfpYO1JIbwdAELNpLzYJpD7sVxHZmEH1Q15vVmQiaGKLv9cmTIu4pdk/640?from=appmsg)

同样，SDD 不应该被固化成唯一的工作流。企业应该建设选择、组合和替换最佳实践的能力，而不是固化某个时代的最佳实践。

![工程契约应当统一，研发流程不必统一](https://mmbiz.qpic.cn/mmbiz_png/YHbh2NH4HBNcibm6hiaFr4Xf94rIksNiclHpEsK3YXsYMvWGf107EsKKksdA3ZPRlWcUbtcfH4tNBvdwKczK4X461qErzLaHiamZM1y5onkibjNE/640?from=appmsg)

工程契约应当统一，研发流程不必统一。低风险的查询修改与高风险的状态机变更，不应支付同样的治理成本。允许智能自由求解，但治理深度必须与影响范围、可逆性和验证难度相匹配。

### 规约验证：真正的确定性来自证据
![规约验证：从行为引导到工程证据](https://mmbiz.qpic.cn/sz_mmbiz_png/YHbh2NH4HBPqEUVnIOAEUNyH7B64y0BvOrpTBI18FU2Cf8cFcsZIakia7r4FyC6BqR4iaJibAicYHRLZspmmq1yf9g4g5o56WWOHBz8Kth4pks4/640?from=appmsg)

**智能输出的可靠性，不取决于我们多么相信智能，而取决于我们多么善于验证智能。** 测试、评审和门禁各自承担不同的验证责任；保留版本、过程与证据，则让交付可以复核、问题可以归因、工程资产可以持续评测。

## 03 五个实践误区：别用旧流程束缚新生产力

### 误区一：Spec is Truth
![误区 01 · “Spec is Truth”](https://mmbiz.qpic.cn/sz_mmbiz_png/YHbh2NH4HBP39XPnP69brHEwYsgnLMmcYGibqMtAu7xqtNy287emQa6VicibztcweI9o1rHZqUDcDKaUdGgrHib0Kyn1ia7rOpxO7Mfa23ZYY5K0/640?from=appmsg)

业务意图到 Spec，再到代码，是两次有损的信息转换。实现可以完美符合一份错误的 Spec，却依然没有解决真实需求。**Spec 对齐预期，Code 承载事实，Evidence 裁决交付。** 发现偏差时，既可能要修代码，也可能要修订契约。

### 误区二：所有任务都需要完整 SDD
![误区 02 · “每项任务都要走完整 SDD”](https://mmbiz.qpic.cn/mmbiz_png/YHbh2NH4HBMicuicXZbSZJyJlGxcvfibLSDhI8e8UpwMCmdIXwOvXm6zQCcEZyw9EkruBCLNShw0anyticHc4fzVAUyP56RTOdJZFywjzYonuYQ/640?from=appmsg)

曾经难以自动化的设计、文档和规划，现在生成变得便宜。但生成便宜，不等于协调与审阅便宜。**当流程减少的预期损失不足以覆盖流程自身的成本，工程治理就成了生产力税。**

### 误区三：两个最佳实践叠加一定更好
![误区 03 · “两套最佳实践叠加，效果一定更好”](https://mmbiz.qpic.cn/sz_mmbiz_png/YHbh2NH4HBPDCtdGE0qVGiaCRjarBJs7X06xtCsV8TdjuEwHe7CHBEw2wBJkFqXgmG08rCWl4QBfvcTibyp3R0wFCVLRDhZZxowxAHCat0V9o/640?from=appmsg)

在两周内的三次完整实测中，串联 OpenSpec 与 Superpowers 带来的问题是需求、设计与计划的重复产出和同步成本。这不是两种方法不好，而是流程职责重叠。局部最优的简单叠加，不等于全局最优。应当组合能力，而不是叠加流程。

### 误区四：骨干变慢，就说明团队没提效
![误区 04 · “骨干变慢，团队就没提效”](https://mmbiz.qpic.cn/sz_mmbiz_png/YHbh2NH4HBNjZOQo8WD68Szdp7hqiaA9YJkzqic4t6vvv5RK1KDPGxSjXxUb6RQlx7rjTECM2LT0cNd0ltibiaqjtIsia8ypTwWHtmHibQGj76KJE/640?from=appmsg)

同一套工程机制，对不同能力的人有不同的边际收益。骨干的效率损失需要计入成本，普通成员交付能力的提升也应计入收益。**让少数人的经验变成多数人的能力，才是组织工程能力建设的价值。** 组织提效看的是整体交付收益，而非明星工程师的单次执行速度。

### 误区五：Context 越丰富，交付越可靠
![误区 05 · “Context 越多，交付就越可控”](https://mmbiz.qpic.cn/sz_mmbiz_png/YHbh2NH4HBO7ibqFLfLWGAy52kT9icmmJee8JqwichUWUwKk1ss0Oc2wJapMbqerKCeacuI2T61kcmEsOtg4ic88EicDzMibGDQtQ3XCWicFjhh1HE/640?from=appmsg)

一条正确的规则仍可能未加载、被误解或在执行中被遗漏。Context 提高正确执行的概率，Verification 发现实际偏差，Gate 守住工程底线。三者不可相互替代。

五个误区指向同一个原则：**在满足工程确定性要求的前提下，尽可能少地限制智能。** 治理的目的不是控制每一步，而是让 Agent 可以被放心地授权。

## 04 工程实战：用工程价值驱动规模化
![工程实战：从研发规约到可验证的工程交付](https://mmbiz.qpic.cn/sz_mmbiz_png/YHbh2NH4HBP7CERS9vQTicyMdKFY6RcrUMK38lVHicNzgoxibIneZ859UvhlS7oE6Xegwkm1bRdwRic3ibvBM0jHDTY6f4c61pLH7gQzicjO7ibtk0/640?from=appmsg)

在独立的账单生命周期练习工程中，我们检验了审批约束，并让同一候选通过 10/10 任务验收及 6/6 独立隐藏验收。方案确认由实验驱动器模拟。这证明该次工程闭环可运行，却不能证明它在所有任务中都比原生 Agent 更快。

![渐进式落地：从最小工程闭环到团队规模化实践](https://mmbiz.qpic.cn/mmbiz_png/YHbh2NH4HBPxbfLoJYs50fic2yyeA3Ktbjtg2fRAZPwfTLCuKXxR7819Tf2rZqD3pqibYD3YicBchWicWzGn2nbPNibgzcdvNFoZ8icgyQVWk7iclU/640?from=appmsg)

最有效的启动方式，是选一个仓库、一组核心规约和一类代表性任务，将效率、质量、返工及资产复用纳入同类任务基线对照。**不要用推广规模证明工程体系的价值，而要用工程体系的价值驱动规模化推广。**

## 05 从 Spec Coding 到 Coding Harness：生产组织能力
![从 Spec Coding 到 Coding Harness：组织治理升级](https://mmbiz.qpic.cn/mmbiz_png/YHbh2NH4HBOHa4bpPrldibFicia3QAvjyyoqRibcsWXF9rLtJD3hGn0jlSyB9Qt7krb61uVKnzibDnBvjrKYgKm0pw9my5UvBmlArVc3INoDZPMw/640?from=appmsg)

规模扩大后，新的瓶颈是工程能力如何分发、如何评测、如何持续进化。Coding Harness 因此需要从轻量工程机制演进到组织治理体系，将执行证据反馈为知识、规则与 Skills 的改进依据。图中的 Hub 属于目标演进方向。

**每一次研发交付，都应该争取产生两份收益：业务价值与组织能力。** 后者能被下一次任务复用，才会形成真正的生产力复利。

![从 Vibe Coding 到 AI Native SDLC，组织提效空间持续打开](https://mmbiz.qpic.cn/sz_mmbiz_png/YHbh2NH4HBPIc5RjRRw0nkUQCP8QZ8NKd9owSIxPIzBDy7PqYFzCrxzGaWR2w9tu2CC9wolE6QtGJWGicIZQnqia9ibZOzpTxFZiajLERKYWks8/640?from=appmsg)

Vibe Coding 释放个体执行力，Spec Coding 提升团队交付确定性，Coding Harness 促进组织能力积累与规模化复用。而 AI Native SDLC 将生产力进一步延伸到需求洞察与价值验证。

模型能力的红利，各家企业都有机会获得；将智能转化为组织工程能力的红利，则要靠企业主动建设。

## 写在最后

回头看这一年，从 Vibe Coding 到 Spec Coding，再到 Coding Harness，我自己最关心的问题也变了。

一开始，我想知道，**有了 AI，一个人能做多少事？**

现在我更想知道，**一个人把一件事做成了，能给团队里的下一个人留下什么？**

写到这里，我发现自己也得回答这个问题。

一场分享能讲清楚最后选了哪条路，却很难讲完中间放弃过哪些方案、为什么放弃。偏偏这些取舍，才是另一个团队准备动手时最想知道的。

这也是我决定把 Nexum 的工程源码、设计取舍和实践过程放到 **AI Native 自习室** 里，和大家一起讨论的原因。

![企业 AI Native 转型，我们不必各自摸索](https://mmbiz.qpic.cn/mmbiz_png/YHbh2NH4HBP2NTzBxxbJVic2BrYKvuk7PjPAW0Qib8sNxy9TPYcYDmzkqyKzu115AfoaGXLmq8iaI9MRHk0r49nTHfasr7XakdYF9RslI1dku8/640?from=appmsg)

如果你正准备在团队里推动 Spec Coding，可以从 **Spec Coding Starter Kit** 里的宣讲材料、规约模板和实践指南开始。

想再往下看一层，**Coding Harness 技术小册** 里写了我为什么这样设计，自习室成员也可以申请 **Nexum 源码** 的 GitHub 只读权限，对照着看具体实现。

我也很想听听，哪些做法到了你们团队依然管用，哪些你试过之后又删掉了。

**企业 AI Native 转型，我们不必各自摸索。**

打开知识星球「AI Native 自习室」

长按下方二维码可查看「AI Native 自习室」**200 元优惠券**。限前 15 名，2026 年 12 月 31 日 12:00 截止，剩余名额以领取页为准。

![AI Native 自习室 200 元优惠券](https://mmbiz.qpic.cn/sz_mmbiz_png/YHbh2NH4HBMIURJ6ibJbRXypsen79vp8HHLuJd4yRZyNiccrWlhHYJfOechxnCTAIAYqcF7ewEfEKIVo6BZeQPxia5GM5jWbA7psxRHzotjCBQ/640?from=appmsg)
