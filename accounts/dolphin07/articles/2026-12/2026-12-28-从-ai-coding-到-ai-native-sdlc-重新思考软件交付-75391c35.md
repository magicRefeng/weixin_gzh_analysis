---
schema_version: 1
article_uid: dolphin07:2026-12-28:75391c35
account: dolphin07
title: 从 AI Coding 到 AI Native SDLC：重新思考软件交付
source_url: https://mp.weixin.qq.com/s/OEzsNxfAipBJXyHA7CL4Eg
published_at: '2026-12-28T18:56:00+08:00'
collected_at: '2026-12-29T10:15:00+08:00'
archived_at: '2026-12-29T10:11:50+08:00'
author: Dolphin7
digest: AI 正在迅速降低代码的生产成本，但企业的软件交付瓶颈，正在从编码实现向需求认知、工程协作和质量验证迁移。
content_hash: sha256:d11a225540c3e8a156a0246d5985e4a056a788ec51b03f2d997825571fc9a12e
short_hash: 75391c35
repost_of: null
---

AI 正在迅速降低代码的生产成本，但企业的软件交付瓶颈，正在从编码实现向需求认知、工程协作和质量验证迁移。

**当编码不再是主要瓶颈，继续优化 AI Coding 的局部效率，对整体交付的边际收益将受到越来越多的约束。**

过去一段时间，从企业内部推动 Spec Coding、建设 Coding Harness，到最近探索 Nexum 的 AI Native SDLC 工程体系，我越来越意识到，企业 AI Native 转型的下一个阶段，需要改变的不只是软件的生产方式，更是业务价值的交付方式。

我们不仅要让 Agent 更快地完成工作，更要重新设计需求、执行、协作与验证之间的关系。

**AI Coding 优化的是代码的生产效率，AI Native SDLC 优化的是业务价值的流动效率。**

这是两个截然不同的工程命题。

## 01｜编码生产力不断释放，交付瓶颈正在迁移

按照约束理论，一个系统的整体产出，受制于当前的关键约束，而不是所有环节生产能力的简单相加。

软件交付也是如此。

当编码能力大幅提升，而需求澄清、协作和验证能力没有同步增长时，编码就可能不再是整个交付系统的主要瓶颈。

如果企业继续提高需求投入速度，甚至可能造成在制需求增加、待评审代码积压、测试资源争抢等新的问题。

![编码瓶颈迁移至验证环节的概念示意](https://mmbiz.qpic.cn/mmbiz_png/YHbh2NH4HBOXeyYLGpbWSrYic8HWcwTHTIAHlIP5COWuRyRFlsfvq9JOQMhe9n5MeibrKQqCCDMpGKbaN3Gufa4icWA17QZYQSjIn7TmNyELQk/640?from=appmsg)

这里存在一个容易被忽略的管理问题：企业通常以 AI Coding 覆盖率、代码采纳率、人均产出衡量 AI 提效，但这些指标更多反映的是局部生产能力。

当下游产能已经受限，增加并行开发任务，只会让更多需求处于等待状态。

**一个更忙碌的研发系统，不一定是一个更高效的交付系统。**

过去，漫长的编码周期在一定程度上掩盖了软件交付中的其他成本。随着编码成本下降，需求理解偏差、角色间的信息损耗、协作等待和验证返工，开始成为更突出的工程问题。

AI 并没有创造这些低效，它只是让原有的低效变得更加显眼。

企业需要重新识别当前的交付瓶颈，而不是习惯性地继续优化过去最昂贵的生产环节。

## 02｜真正的交付提效，需要从阶段性交接转向任务级持续协作

传统 SDLC 的许多协作机制，是围绕人的认知、时间和专业能力约束设计的。

企业通过角色分工组织复杂的软件生产，再通过 PRD、技术方案、测试用例、会议和评审，将分散在不同角色之间的信息重新组织起来。

但每一次信息交接，都可能意味着一次认知重建；每一次阶段切换，都可能引入新的等待和信息损耗。

如果只是为产品、研发、测试分别配置 Agent，再按照传统流程将它们串联起来，这些结构性成本并不会自然消失。

**传统 SDLC 的数字化，不等于 SDLC 的 AI Native 化。**

![传统阶段产物交接与 AI Native SDLC 需求级持续协作的比较](https://mmbiz.qpic.cn/mmbiz_png/YHbh2NH4HBPs5TdGy2pchw7jIFcORPDP2TJfVX43cQa7aSibzDUrogUsw1WLZ7EBhWpgbhbE68H8zk3YXnBe3k6sJZJZWbRjEMwvMqEJgicqA/640?from=appmsg)

AI Native SDLC 并没有取消传统的软件研发阶段，而是将原本依赖阶段交接的工程机制，转变为围绕同一个业务需求持续开展工作的协作机制。

这里有三个重要变化：

-

• **认知共享**：不同 Agent 基于共同的业务知识与工程契约工作，而不是反复重建需求认知。

-

• **控制与执行解耦**：Workflow 负责阶段职责和质量约束，Agent 根据任务复杂度动态组织执行。

-

• **验证持续发生**：将部分验收设计前移，在实现过程中持续验证，将问题尽早反馈到对应的工程节点。

真正需要保留的是工程责任和质量约束，而不是原本实现这些约束的所有人工协作方式。

相比让每个研发阶段分别提效，改变阶段之间的关系，能够进一步消除原有的交付成本。

## 03｜共享认知、连续执行与持续验证，是释放交付效率的三个工程抓手

AI Native SDLC 需要解决的不是增加多少 Agent 或工程组件，而是如何让局部生产力沿着价值流更有效地传导。

我认为需要重点建设三个工程机制。

![三种交付约束与工程机制、效率增量的关系](https://mmbiz.qpic.cn/sz_mmbiz_png/YHbh2NH4HBOX9js3qiagVTIia7OF0TcHic8iceP1qfW7ec94PIibzeNTibwcO2Ep43moMokvvxujVAad19bApp10BQRm4iaic1NaTnSdKuGNpPIxCJI/640?from=appmsg)

### 共享认知：Spec + Context

当代码的生产速度超过需求的澄清速度时，需求中的不确定性就会被更快地转化为返工。

因此，Spec 的价值不是生成更详细的需求文档，而是将业务目标、关键约束、边界条件与验收标准转化为人与 Agent 共同遵循的工程契约。

Context 则提供完成任务所需的业务知识、工程规范与历史决策。

两者解决不同的问题：Context 告诉 Agent 当前的工程世界是什么样的，Spec 定义我们希望将这个世界改变成什么样。

不同 Agent 按需消费工程知识，但基于共同的契约开展工作。

**好的 Spec 应该定义什么是正确的结果，而不是穷举获得结果的每一个步骤。**

### 连续执行：Workspace + Workflow

一个真实的企业研发任务，通常不是一次独立的 Agent 会话所能承载的。

任务执行过程中产生的业务决策、代码版本、中间产物和验证证据，需要一个持久化的工程现场，而不是散落在不同 Agent 的聊天记录中。

Workspace 负责维持任务状态的连续性，Workflow 负责管理任务依赖、阶段流转和质量门禁。

一个简单的 Bugfix，可以由单 Agent 完成；一个涉及资金安全和复杂业务规则的需求，则可能需要独立测试、代码评审以及人工审批。

不必为每个阶段固定配置一个 Agent，也不必让所有需求运行完全相同的 Workflow。

**组织责任边界应当稳定，Agent 的执行边界应当动态适配任务。**

### 持续验证：Verification

代码生成成本下降之后，验证代码是否满足业务预期，变得越来越重要。

研发 Agent 自认为任务完成，与工程结果真正满足交付要求，是两件不同的事情。

因此，验证需要贯穿整个过程：

-

• 基于 Spec 提前进行验收设计；

-

• 在实现过程中开展构建、测试与自验证；

-

• 对候选版本进行独立测试和代码评审；

-

• 基于有效的工程证据执行质量门禁。

验证证据需要与具体的需求契约和代码版本关联，避免需求或代码发生变化后，继续使用已经失效的验证结果。

**可信交付不是 Agent 声称完成，而是工程结果满足了可验证的契约。**

## 04｜Nexum 实战：以需求为执行单元，构建端到端工程闭环

在 Nexum 的设计过程中，我正在尝试将这些工程机制组织成一个完整的 AI Native SDLC。

Nexum Hub 负责沉淀和管理组织级工程资产，Nexum Client 则围绕具体需求组织任务执行。

![Nexum Hub 与 Client 目标架构：共享资产、六阶段工作流、Agent 映射和任务现场](https://mmbiz.qpic.cn/sz_mmbiz_png/YHbh2NH4HBMpHDhjLH3ibSicVeIXiavcm7yic9kgLPAB0uiaFa7Huu2xf1gvm7iajqBa8JZRG9yVlDl9SeGibIFrAj1oUhWJxdaNw6DI7kz8gLtbI8/640?from=appmsg)

这套架构并不试图重新实现所有 Coding Agent 已经具备的能力，而是为不断进化的 Agent 提供稳定的工程契约、共享任务状态和可信交付机制。

目前，我正在通过 Nexum Build Nexum 的方式，在自身的开发过程中持续打磨三个场景：

-

• **需求澄清**：通过结构化问题和人工决策，将隐性需求转化为显性的工程契约。

-

• **工程协同**：通过共享 Context、Task Workspace 和 Workflow，减少跨阶段的认知重建与执行中断。

-

• **独立验证**：通过 Testing Agent、Review Agent 和工程证据，建立区别于编码 Agent 自我声明的质量判断机制。

![需求详情与澄清助手](https://mmbiz.qpic.cn/mmbiz_png/YHbh2NH4HBOhqE8M0M8kNtDQUfIB3Rvd4y4BXibsv6Yb5OBvZAgLNchU3FtyRpicIpvgfVzowAKCwBKT2au3CLZBWR9zdyFA8DoqwfRXFZibu0/640?from=appmsg)

1 / 3　需求详情与澄清助手 · 左滑查看交付流程

![交付流程中的独立验证](https://mmbiz.qpic.cn/mmbiz_png/YHbh2NH4HBOicpstM6iaapCzHQmWUnx5p0XFicOGaAJcWW41jzrXgaoOEzdF5BnULwZc5iaB7ic5NibomhAFiciatsfvIibJVlMFJFjgNTyj1EBrmic3A/640?from=appmsg)

2 / 3　交付流程中的独立验证 · 左滑查看澄清记录

![需求文档与澄清记录](https://mmbiz.qpic.cn/mmbiz_png/YHbh2NH4HBM6GUDhzmC45cU1tvKoopib8T33v1zkjfB1ZiaYbzbmNwoScQy3pkTeKlYMuZYTicK9DTj5jUlgJQCepmMViaTibYdDUbfyqlrtO4n4/640?from=appmsg)

3 / 3　需求文档与澄清记录 · 右滑返回

目前 Nexum 仍处于快速开发与验证阶段。我希望最终能够通过真实业务需求，回答这套工程体系究竟能够带来多少端到端的交付收益。

这个过程也让我进一步明确了企业 AI Native 转型应该关注的效能指标。

局部效率指标

全局交付指标

AI Coding 覆盖率

需求交付吞吐

编码耗时

端到端交付周期

并发任务数量

在制需求与等待时间

Agent 任务完成率

首次验收通过率

代码生成量

单位需求交付成本

前者用于诊断局部能力，后者才用于判断企业是否获得了真实的价值交付增量。

## 05｜关于 AI Native 自习室

过去一段时间，我持续将自己在企业 AI Native 转型中的实践、思考，以及 Nexum 的真实开发过程沉淀到自习室。

这里关注的不只是 AI 编程技巧，而是更长期的工程问题：

-

• 如何从个体提效走向组织提效；

-

• 如何建设真正具有长期价值的企业工程资产；

-

• 如何构建适应模型持续演进的 AI Native SDLC；

-

• 如何将这些认知转化为真实、可落地的工程体系。

自习室也在持续更新 Nexum 的架构设计、工程实践与源码，并围绕成员的真实企业场景开展讨论和共创。

如果你也正在一线推动企业 AI Native 转型，欢迎关注我的公众号、加入自习室，一起探索下一代软件研发范式。
