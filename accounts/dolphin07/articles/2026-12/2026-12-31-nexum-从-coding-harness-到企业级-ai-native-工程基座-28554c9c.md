---
schema_version: 1
article_uid: dolphin07:2026-12-31:28554c9c
account: dolphin07
title: Nexum｜从 Coding Harness 到企业级 AI Native 工程基座
source_url: https://mp.weixin.qq.com/s/rkPBVzEDolYDwCN972q3Pg
published_at: '2026-12-31T08:29:44+08:00'
collected_at: '2027-01-01T10:30:00+08:00'
archived_at: '2027-01-01T10:13:35+08:00'
author: Dolphin7
digest: Nexum 是一个面向企业的开放式 AI Native 工程基座。
content_hash: sha256:4ad82d99de23ded8caa5021cad45753fdce96ff61ed554f44178adde07f3f0f1
short_hash: 28554c9c
repost_of: null
---

## 01｜Why Nexum

**从企业一线实践出发，重新思考 AI Native 工程体系。**

作为一名大厂一线技术管理者，过去一年，我持续参与并推动企业 AI Native 转型，亲历了从 Vibe Coding、Spec Coding 到企业级 Coding Harness 的演进。

从探索 AI 编程的可能性，到引入结构化的需求与规格，再到建设企业级 Coding Harness 平台，实现工程能力的沉淀与规模化复用。

这个过程让我积累了不少工程实践，也让我不断重新审视过去的技术决策与架构设计。

随着模型能力不断进步，越来越多曾经需要平台解决的问题，正在被模型与原生 Agent 自身的能力所覆盖。

但企业知识如何被智能有效利用，工程经验如何持续沉淀，产研测如何实现智能协同，以及如何建立可信的交付体系，仍然是值得深入探索的系统性问题。

如果抛开既有系统的历史包袱，站在今天的技术认知上，重新设计一套企业级 AI Native 工程体系，它应该是什么样子？

- • 哪些能力值得企业长期建设？
- • 哪些能力应该交给开放生态？
- • 如何让企业的工程投入在智能持续进步的过程中不断增值？

相比输出观点，我更希望以一个 Builder 的身份，通过真实的工程建设来探索和验证自己的思考。

**这就是我独立设计与建设 Nexum 的初衷。**

![_assets/attachments/a4cda3ecf2d818e00b70a26a63d578d6_MD5.jpg](https://mmbiz.qpic.cn/sz_mmbiz_png/YHbh2NH4HBNvBTibSXGTvjlE2WjkFsBACoe7bSqWFvSCs9KAoFSjaWf9dUY0MNU3K4kGeTjKgy8mqoDkBb9ssRCw7TTeerTQl621L3pKx9yg/640?from=appmsg)

## 02｜What is Nexum

**Nexum 是一个面向企业的开放式 AI Native 工程基座。**

它以企业知识工程为基础，以 Agent 为智能执行主体，以 Coding Harness 为工程支撑，以 AI Native SDLC 为核心应用场景，致力于将个体智能转化为可治理、可复用、可持续进化的组织级工程能力。

Nexum 不是另一个 Coding Agent，也不只是一个 AI Coding 平台。

它关注的是模型与企业生产环境之间的工程体系：如何让智能理解企业、遵循工程契约、完成真实任务，并将每一次实践转化为组织的长期积累。

![/private/tmp/nexumbase.7n1ZUmrw/fig0.png](https://mmbiz.qpic.cn/sz_mmbiz_png/YHbh2NH4HBMBGMcFTAyhITian3PEHxfqdgvOzNWVnHahJ2ic3KFUntpfNb9WxU47JricFCm3EPJiaN6YuxwpUCoUZYy4t98k5w042LE0EcDMwCA/640?from=appmsg)

Nexum 总体架构及开放能力演进方向（虚线为规划）

在架构设计上，Nexum 坚持三个原则。

**开放智能。** 充分复用开放生态中的模型、Agent 与智能工具，而不是重复建设智能本身。

**沉淀能力。** 将企业知识、工程规约、Skills、Context、Workflow 等沉淀为独立于具体智能工具的组织资产。

**可信交付。** 通过工程契约、执行环境、质量门禁与验证证据，支撑可靠的智能研发交付。

基于这样的设计理念，Nexum 将组织级工程能力建设与任务级工程执行解耦。

Nexum Hub 负责沉淀和治理企业的知识、工程契约与共享能力；Nexum Client 负责在真实 Workspace 中组织研发流程与 Agent 执行。

未来，其他智能工具也可以通过 MCP 消费 Nexum 的底座能力。

**向上连接开放智能，向下连接企业生产环境，中间沉淀组织级工程能力。**

工具可以更替，智能可以升级，企业的工程能力应该持续增值。

## 03｜2026：从 0 到 1，构建企业级 AI Native 工程基础

Nexum 最初的建设目标，是将我对企业级 Coding Harness 的研究转化为真实的工程实现。

随着建设不断深入，Nexum 逐步形成了由企业知识工程、Agent 体系、Coding Harness 与 AI Native SDLC 共同支撑的产品架构。

截至 2026 年底，核心产品形态已经初步建立，相关工程机制正在持续实现与验证。

### 企业知识工程：从知识存储走向能力装配

传统企业知识库主要解决知识存储与检索问题，而 AI Native 时代更重要的是，如何让知识真正进入智能执行过程。

Nexum 以 Space 为知识与工程契约的管理单元，围绕以下资产构建知识工程体系：

- • **Repository Knowledge：** 代码仓库地图、项目结构及工程知识。
- • **Rules & Specs：** 团队研发规约、规格要求与工程契约。
- • **Skills：** 可复用的专业能力与任务执行方法。
- • **Context Templates：** 面向不同研发场景的上下文组织方式。

这些资产不再只是文档，而是可以围绕任务进行组织、装配与消费的工程能力。

![_assets/attachments/17e4ba516b2ed9a776acd1e3aaec3b8b_MD5.jpg](https://mmbiz.qpic.cn/sz_mmbiz_png/YHbh2NH4HBOPYHPJtoHbtEiaUCJqiceScuvkicc0hj2eB3iamheyG17KHDJ6hThtPK9nVzTbQcyBxHEnvTlzNx6ZnDIg8dKsoqRYXnHhOsia2puo/640?from=appmsg)![_assets/attachments/43fb57267c9bf831f332a0e0dfa08256_MD5.jpg](https://mmbiz.qpic.cn/mmbiz_png/YHbh2NH4HBN7lLAavmNKMFzRbm4DCIial6TAWib9FuQ58Micz7aKrPGUgQIQ1WMpZSaHc4nfwC9DUrsmSWqqwFYHkRr6KGmC55XW7DDxHA76Ls/640?from=appmsg)

### Agent 体系：组织职责与智能执行边界解耦

企业级 Agent 建设，并不是简单地将传统组织角色映射为数字员工。

产品、研发、测试的职责划分属于组织协作问题，而 Agent 的拆分与能力配置，应当服务于任务执行效率与交付质量。

Nexum 已围绕 Agent 库、Agent 配置及 Space 内的研发团队形态展开建设，通过 Workflow 组织 Agent 与 SDLC 阶段之间的关系。

![_assets/attachments/3519c50ab45be0364a36f054021f608a_MD5.jpg](https://mmbiz.qpic.cn/mmbiz_png/YHbh2NH4HBNXlnv8KExiaEVQ8eGecgR2nFibdAIU7sQ8vDXlOgTT0bm7qYPcMAhHWBPicMTn4OvM3icHicX4nzeJn7JS4VWEFeJyxY1rbJzTnCAs/640?from=appmsg)

需求澄清、研发实现、代码评审与测试验证，可以由具有不同能力和职责的 Agent 承担，也可以根据任务特点采用更加灵活的执行方式。

**不是为了 Multi Agent 而 Multi Agent，而是让智能执行方式服从工程目标。**

### Coding Harness：建立从方案到实现的工程闭环

Coding Harness 的核心不是给 Agent 增加更多 Prompt，而是构建一套能够持续、可靠地开展研发工作的工程环境。

2026 年，Nexum 重点围绕 Coding 局部闭环展开建设：

以明确的需求与工程上下文为输入，生成技术方案，在真实代码仓库中开展研发实现，并通过工程验证与反馈修复推动任务收敛。

![/private/tmp/nexumbase.7n1ZUmrw/fig1.png](https://mmbiz.qpic.cn/mmbiz_png/YHbh2NH4HBM1iaMWHtjLSMJpT4CjMjGdXtqWRFeKoia3cJbgMxiaJxIVdrCXsWq2dN56cSd0QbexOdU2dEe7dw5icicQLLgens9ibNcSx0phjx8QM/640?from=appmsg)

2026 年 Coding 局部闭环的建设范围

在工程实现上，Nexum 围绕 Context Assembly、Workflow、Agent Runtime 与持久化 Workspace 等机制展开建设，使方案、代码、上下文及验证产物能够在同一个任务现场持续演进。

相比以聊天会话为中心的传统 AI Coding 方式，Workspace 为复杂研发任务提供了更加稳定的工程执行载体。

![_assets/attachments/7fc5c1220b0e46e548d71f17da120727_MD5.jpg](https://mmbiz.qpic.cn/sz_mmbiz_png/YHbh2NH4HBPaeaa7WOqQ7Tl2eQBSZAeZrwpOLicJme4mqwvicNgcTAQP4PfHJlfDshnAL9qyOGFW2ugDQvetcWQnSked66gysnaAAttRuWGoI/640?from=appmsg)

### AI Native SDLC：建立全生命周期的产品与工程架构

在 Coding Harness 基础上，Nexum 开始向研发上下游延伸。

目前，Nexum 已围绕需求澄清、方案设计、研发实现、测试验收等阶段展开工作台与 Workflow 的产品设计及工程建设。

例如，在需求澄清场景中，通过原始需求、结构化澄清问题、人工决策与需求修订的协同，将隐性的需求理解转化为更加明确的工程契约。

在 Workflow 层面，围绕阶段定义、Agent 绑定、人工与自动 Gate、阶段产物等机制建立跨阶段协作的基础。

![_assets/attachments/f87e6ac0e7fa045c941c894945d37a4b_MD5.jpg](https://mmbiz.qpic.cn/sz_mmbiz_png/YHbh2NH4HBMJ3icIdzOyc1Jjw4dLEicbRL9GV68Jh0CibIDicDPuPtdBUBZI7CcdL60fKGuiaHmBEvCPQdRyS4q5MBZRn9Cujns1ib9PQF8YDG7wY/640?from=appmsg)

这里需要明确的是，2026 年的重点是建立工程基座与 Coding 局部闭环，并初步搭建完整 SDLC 的产品与工程架构。

真正跨角色、跨阶段、端到端的自主交付，将是 2027 年重点突破的方向。

### Nexum Build Nexum

在建设过程中，我也在践行 **Nexum Build Nexum**，将 Nexum 自身的研发作为工程实践与验证场景。

让真实的产品需求、技术决策、代码实现及工程问题，反过来检验和推动 Nexum 的架构演进。

目前，围绕 Nexum 的工程实践，也已沉淀了 Spec Coding Starter Kit、25 页工程实践 PDF、Hub 文档及参考实现代码等工程资产。

Nexum 仍处于快速开发与工程验证阶段，并不是一个已经成熟的商业产品。

但它已经从最初的架构思考，逐步走向真实的工程建设。

**2026 年的 0 到 1，不只是完成一批功能，更是建立一套能够持续演进的工程基础。**

## 04｜2027：从 1 到 N，走向端到端闭环与能力开放

2026 年，我们重点解决智能如何在企业工程环境中完成研发任务的问题。

2027 年，Nexum 希望进一步解决两个问题：

**纵向，如何让智能从局部研发执行走向端到端交付；横向，如何让企业工程能力从平台内部复用走向跨平台复用。**

![/private/tmp/nexumbase.7n1ZUmrw/fig2.png](https://mmbiz.qpic.cn/sz_mmbiz_png/YHbh2NH4HBOByDAAFB2O7jtxOsS9w2trTD9bS004GQX7OE76MzAr6BZicGxysq8Lq0ic42vSZWnV1HC171ylmS8fyQxIYWeBdBnp3TfhfD4qc/640?from=appmsg)

Nexum 2027 演进方向

### 纵向深化：从局部研发闭环到端到端交付闭环

随着 AI Coding 的能力持续提升，软件交付的瓶颈正在发生迁移。

当研发实现不再是主要瓶颈，需求质量、价值判断、跨角色协作、系统集成与质量验证，将成为影响整体交付效能的新约束。

企业真正需要优化的，已经不只是 Coding 环节，而是软件交付的整体系统。

因此，Nexum 将从已有的 Coding 局部闭环出发，向完整的软件研发生命周期延伸。

![/private/tmp/nexumbase.7n1ZUmrw/fig3.png](https://mmbiz.qpic.cn/mmbiz_png/YHbh2NH4HBMYoMGIY76VtQoQdMuNI60scjkMXYaYPzWDicvBiaBaRJgK6nic6IhdHc32bSFQXH6XvicanKEVhZdEDdtTHA5Noak9vYUvxKiafWSA/640?from=appmsg)

从 Coding 局部闭环演进至端到端 AI Native SDLC

在上游，从被动接收需求走向主动需求洞察与价值评估，帮助团队更早识别值得解决的问题。

在研发过程中，强化 Agent 自主执行、自主验证、失败归因与修复能力，同时支撑全栈研发、多仓交付及更加灵活的产研测协同。

在下游，建立独立的质量验证、交付门禁与运行反馈机制，将线上结果反向连接至需求与工程知识体系。

局部闭环解决的是 **如何把一件研发任务做正确**，全局闭环进一步解决的是 **是否在做正确的事情，以及能否将其可靠地转化为业务价值**。

AI 主导交付并不意味着移除所有人工决策，而是让 AI 承担更多可验证的执行工作，让人更多聚焦价值判断、关键决策与风险控制。

### 横向开放：建设底座，而不是绑定入口

这是 2027 年另一个重要的建设方向，也是 Nexum 长期架构设计的一项核心决策。

假设一家企业建设了自己的 AI Coding 平台，沉淀了大量工程规范、Skills、业务知识与研发工作流。

但当研发人员开始使用其他更强的智能工具时，这些工程资产是否还能继续发挥价值？

如果不能，那么企业建设的能力仍然被限定在特定平台的边界内。

Nexum 希望改变这种关系。

![/private/tmp/nexumbase.7n1ZUmrw/fig4.png](https://mmbiz.qpic.cn/mmbiz_png/YHbh2NH4HBPuYYIamWWedBWJNgcdk0icTxzicPSQ4g6RcDIMK7ztXXKGGqhpOfG9hJm4Gd5IjBa4DfOeB0BZGiaxTibTDbnlLNia4ZuWuayGuFMo/640?from=appmsg)

开放能力目标架构：不同智能工具共享同一个企业工程基座

2027 年，Nexum 将重点深化底座能力建设，并通过 MCP 逐步对外开放知识、上下文、工程技能及其他共享工程能力。

未来，即使研发人员使用的是 WorkBuddy、Codex 或其他兼容的 Agent 工具，也能够在获得授权后直接消费 Nexum 所沉淀的企业工程能力。

**Nexum 不需要成为所有人的唯一工作入口，但可以成为不同智能工具共享的工程能力基础。**

企业可以自由选择更强大的智能工具，同时保留自身积累的知识、工程规范与生产能力。

这意味着，统一的应该是企业的工程能力，而不是研发人员使用的工具。

### 持续进化：让真实任务驱动工程能力迭代

从 1 到 N 的过程，还需要验证一套工程体系能否适应不同项目、不同业务场景与不同智能工具，而不是只在少数示范任务中有效。

为此，Nexum 将持续建设基于真实任务的工程评测与知识进化机制。

![/private/tmp/nexumbase.7n1ZUmrw/fig5.png](https://mmbiz.qpic.cn/sz_mmbiz_png/YHbh2NH4HBMx1STTZpMuqWxnwhevKLb9BpkdmAqDBRHsG4XofNnj7ib9mJ0Mic10lq9wscwXTpvy5VP3OXbNXckzMFJRacBMkPUGic7uqRgbCU/640?from=appmsg)

基于真实研发任务的工程进化闭环

通过 Engineering Trace 与 Evidence 保留工程过程，通过 Evaluation 识别真正影响执行质量与交付效率的因素，再将经过验证的有效实践沉淀为可复用的企业工程资产。

最终，评价 Nexum 的标准不应该是拥有多少 Agent、Skills 或 Workflow，而应该是这些工程能力能否持续改善交付周期、交付质量与人工协作成本。

**让系统在完成任务的同时积累经验，让组织的工程能力随着每一次实践持续进化。**

## 05｜Learn. Build. Evolve.

Nexum 不只是一个工程项目，也是我研究企业 AI Native 转型的长期载体。

在持续建设 Nexum 的过程中，我会将具有参考价值的系统架构、核心源码、技术选型、架构决策、实验验证与实践复盘，持续沉淀在 **AI Native 转型自习室**。

目前，相关研究与工程资产已经包括：

- • 《Coding Harness Engineering Handbook》—— 含序言共 14 篇的系统化工程实践手册。
- • 《Nexum Spec Coding Starter Kit》—— 从工程方案到参考实现的实践资料。
- • Nexum 工程项目 —— 持续演进的企业级 AI Native 工程实践。

如果你正在负责企业 AI Native 转型，正在建设 Coding Harness、AI Native SDLC、Agent 平台或企业知识工程，希望 Nexum 能够为你的技术决策与工程实践提供一份具有参考价值的工程样本。

相比分享一个最终完成的项目，我更希望大家能够看到一套工程体系从设计、实现、验证走向持续演进的完整过程。

不仅知道系统是怎么实现的，也能够理解为什么这样设计，哪些方案值得借鉴，哪些探索可以避免重复投入。

欢迎加入 **AI Native 转型自习室**，一起研习 Nexum 的工程实践，也欢迎将你在企业真实环境中遇到的问题带到这里，共同探索值得落地的解决路径。

**企业 AI Native 转型，我们不必各自摸索。**

打开知识星球「AI Native 自习室」
