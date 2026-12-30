---
schema_version: 1
article_uid: beautyarch:2026-12-30:7954a27b
account: beautyarch
title: Databricks Genie：Ontology／Agent／MCP 架构拆解
source_url: https://mp.weixin.qq.com/s/woEKkjkruG9Pv3mU9hxxOQ
published_at: '2026-12-30T08:00:00+08:00'
collected_at: '2026-12-30T10:12:04+08:00'
archived_at: '2026-12-30T10:12:11+08:00'
author: 玄姐
digest: ''
content_hash: sha256:6a40db53334623cc87756276e3d83f5c7041fcb31c386db4482510977b94a81f
short_hash: 7954a27b
repost_of: null
---

大家好，我是玄姐。

企业 AI 进入真实业务后，难点很快从「模型能否生成 SQL」转移到三个更具体的问题：业务口径从哪里来，复杂分析如何展开，结论如何安全地接回业务系统。

Databricks Genie 的完整链路可以概括为四层：数据与知识接入、Ontology 语义组织、领域 Agent 调查、MCP 与应用承接行动。其中，Ontology 不是一张静态关系图，而是一套记录业务定义、知识来源、资产血缘和可信优先级的企业上下文机制。

![图片](https://mmbiz.qpic.cn/sz_mmbiz_gif/AfenQl31KSkkbTa0kjoWwMVFoQ1ynS0rKEn9p4icAf8ymJbNIb4ztRff7tibSvhaqzN09grcXoRggzkPjdEnEsY4k0cszB89opW5p9gVqscZA/640?wx_fmt=gif&from=appmsg)

> 核心判断：Genie 的价值不只是提高自然语言问答的准确率，而是把企业上下文变成 Agent 可以调用的基础能力。它的落地门槛也同样明确：知识需要持续治理，权限需要贯穿调用链，行动结果需要回到原业务系统核验。

![图片](https://mmbiz.qpic.cn/mmbiz_png/AfenQl31KSlqhrDbTB7FmANOUcos82p5Jktv0YRe7u3AKPcvy4arpKSmwtCPoTLZOLe6oibic8JVrxQvNtkgiaGmNfLcQf3bAqPv6jAzISlbGw/640?wx_fmt=png&from=appmsg)

PS：AI 更多案例深入免费学习去这里，扫码直达官网：

![图片](https://mmbiz.qpic.cn/sz_mmbiz_png/AfenQl31KSmRdiaCtliaqZ29KkvdxIkriaLV0q0JwsQVCjPAgqbHCPVic9KtrOVO5XWH1oevoLOqzujCJu3gy4XuHUfvavChhk04w8XkIGiamUEQ/640?wx_fmt=png&from=appmsg&watermark=1&wxfrom=5&wx_lazy=1&tp=webp#imgIndex=1)

```
1.打开 AITutor 新一代 AI 原生学习伙伴：www.aiaitutor.com 2.在首页输入"你想学习的AI知识” 就能看到更详细更丰富案例。3.包含了图文、视频、播客、闪卡、代码、测验等9种学习模态。
```

## 一、Text-to-SQL 只解决了最后一小段

企业里的数据通常并不稀缺。交易系统保存业务记录，数据平台沉淀表和指标，Dashboard、SQL、Notebook、会议纪要则保留了大量分析经验。真正困难的是，这些资产并没有天然形成一套一致的业务语言。

以「可用库存」为例，财务、仓储和门店运营可能使用不同口径。在库数量是否扣减已预留数量，在途数量能否计入供给，未验收商品是否算现货，都不能由字段名自行回答。

类似问题还包括：

- 商品与 SKU 是否一一对应，整箱与单件之间是否存在受控换算规则。
- 低销量究竟代表需求不足，还是缺货、未上架或数据缺失。
- 当前配置值能否用于历史期间，历史报表是否采用了另一套业务设定。

这些问题与 SQL 语法无关。即使查询执行成功，Agent 也可能因为选错指标、错用时间口径或忽略业务状态，得到一个形式正确但业务错误答案。

企业问答的关键因此不是「把问题翻译成查询」，而是「在查询之前找到正确上下文，在查询之后解释证据边界」。

## 二、四层架构：从企业资产到业务行动

按照 Databricks 官方文档所描述的能力，可以把 Genie 的工作链路拆成四层。四层各自解决不同问题，不能相互替代。

| 层级 | 主要能力 | 解决的问题 |
| --- | --- | --- |
| 数据与知识接入 | Lakeflow Connect、Lakehouse Federation、Genie Search | 数据在哪里，如何接入或原位查询，文档与历史资产如何被检索 |
| 企业上下文 | Genie Ontology、Metric Views、Domains、Pages、Ontology Snippets | 指标和术语采用什么定义，哪些来源更可信，知识属于哪个业务域 |
| 领域分析 | Genie Agent、Chat mode、Standard Agent mode、Flash | 如何限定业务范围，如何规划多步查询并形成可解释结论 |
| 行动承接 | MCP、Databricks Apps、Genie Code Job Task | 如何读取实时状态、调用外部工具、确认写操作并连接业务流程 |

```
用户问题   ↓Genie One：匹配当前用户有权使用、且与问题相关的领域 Agent   ↓Ontology：提供指标、术语、关系、业务规则与可信来源   ↓Agent mode：制定计划，执行查询与检索，整理证据和报告   ↓MCP／Databricks Apps：读取实时信息，确认操作，承接业务界面   ↓ERP／WMS 等原系统：完成审批、执行与结果核验
```

这条链路中，Search 与 MCP 的定位尤其容易混淆。Genie Search 更适合在多个知识源中寻找相关资料，MCP 则用于以当前用户身份访问外部应用的实时信息，或执行已经配置且被允许的操作。一个偏知识发现，一个偏实时连接与行动。

## 三、Ontology：把「明确维护」与「从历史学习」分开

Genie Ontology 的设计重点，是把企业知识分成两种来源，再统一组织成 Agent 可使用的上下文。

Modeled Knowledge：企业明确维护的知识

Metric Views、Domains、Pages 和认证资产用于承载不能由模型临时猜测的内容，例如正式指标、业务术语、领域边界和权威数据。这类知识需要明确的 Owner，也需要跟随业务变化持续更新。

Learned Knowledge：从日常工作中提取的知识

Dashboard、SQL 查询历史、Metric Views 和 Genie Agents 中保留着大量实践信息。Genie 可以从中提取 Ontology Snippets，记录业务规则、指标定义和数据关系，同时保留来源资产、作者、业务域和血缘信息。

这意味着 Snippet 不是脱离来源的一段提示词。它应当能够被追溯到具体资产，也应接受来源质量和使用范围的约束。

OntoRank：决定冲突信息的使用顺序

当运营报表、财务口径和历史查询给出不同答案时，简单地把所有资料塞进上下文，只会让冲突一起进入模型。Genie 会综合认证状态、来源权威、使用情况、新鲜度和作者等信号排序，优先使用 Modeled Knowledge、认证资产和经过整理的 Genie Agent。无法消解时，系统可以要求用户澄清。

> 治理边界：排序机制可以帮助 Agent 选择更可信的上下文，但不会自动修复错误资产，也不会替代跨部门的口径裁决。旧 SQL、废弃 Notebook 和长期无人维护的 Dashboard，既可能是经验，也可能是技术债。

## 四、领域 Agent：统一语义不等于统一工作方式

Ontology 解决「企业采用什么定义」，领域 Agent 解决「在某个业务范围内如何工作」。销售、采购、库存和财务团队需要的数据、规则、示例和工具不同，因此仍需要面向领域配置 Agent。

一个 Genie Agent 可以限定数据集，并配置表与字段说明、Join Relationships、Instructions、Example SQL、Trusted Assets 和领域知识。不同部门可以拥有各自的工作入口，同时复用统一的销售额、商品、客户或库存定义。

还需要区分评估资产与回答上下文：Benchmark 用来评估 Agent，不会自动成为回答时的上下文。测试集不能替代正式业务知识。

三种工作模式对应不同任务复杂度

| 模式 | 适用任务 |
| --- | --- |
| Chat mode | 一次 SQL 可以回答的结构化数据问题 |
| Standard Agent mode | 复杂、探索性问题，会创建计划并执行多次查询 |
| Flash · Beta | 更强调速度的 Agent mode 选项，当前仍处于 Beta |

在 Genie One 中，系统会先查找当前用户有权使用且与问题相关的 Genie Agent；没有匹配项时，再搜索相关数据资产。权限不是问答完成后的附加检查，而是进入分析链路时的前置条件。

## 五、Agent 的调查过程：从单步查询到证据链

复杂业务问题通常不能只靠一条 SQL 完成。更合理的调查过程可以拆成五步：

1. 定义问题。明确业务对象、时间范围、指标口径和需要排除的状态。
2. 检查数据。确认字段含义、数据完整性和资产认证情况，避免把缺失数据当成业务事实。
3. 展开比较。跨门店、区域、期间或业务对象验证差异，识别异常是否与上架、缺货、采购等其他状态有关。
4. 补充上下文。必要时继续检索历史分析、会议纪要和业务记录，但区分相关性与因果关系。
5. 形成报告。输出主要发现、引用、可视化和支撑表格，并明确尚未确认的判断。

因此，评估 Agent 不应只看它生成了多少查询或调用了多少工具，还要看结论采用了什么口径、证据来自哪里、哪些环节仍需人工判断。

## 六、MCP 与 Apps：分析结果不等于业务完成

当 Agent 给出调拨、采购或运营建议时，工作通常才刚刚开始。业务系统还需要检查自身需求、可用数量、审批规则、执行权限和状态回写。

Genie Agent 可以通过 MCP 读取外部系统或调用已配置工具。只读工具可以自动运行，写工具会暂停并要求当前用户批准；每次调用使用该用户在外部应用中的身份和权限。该能力目前仍为 Beta。

如果流程需要表单、参数确认和自定义业务界面，企业可以基于 Databricks Apps 开发应用。不过，Apps 提供的是运行环境和授权机制，审核规则、业务表单以及与 ERP、WMS 的接口仍需企业自己实现。

无人值守的定时分析可以使用 Genie Code Job Task。该任务始终开启 auto-approve，而 Databricks 也明确说明：auto-approve 是效率功能，不是安全边界。

> 闭环标准：工具调用确认不等于业务审批，单据创建不等于流程完成。最终仍需回到原系统检查商品是否收货、库存是否更新、风险是否下降，以及后续动作是否仍然必要。

## 七、91% 基准应该怎么读

Databricks 与 Turing 公布的厂商基准显示，使用 Genie Ontology 的 Genie 在测试中的通过率为 91%，另外两个匿名 Frontier Agent 分别为 58% 和 45%，Genie 的平均 Token 消耗不到两者的一半。每个任务对每个 Agent 运行 5 次。

官方披露的一个失败案例很有代表性：任务询问 FY24/25 的历史规划费率，当前字段显示 0.31，但构建报表的 Notebook 记录的历史口径为 0.52。Genie 通过 Ontology Snippet 找到 Notebook，并在 5 次运行中均返回 0.52；另外两个 Agent 则持续返回 0.31，或无法确认按年度记录的口径。

这个案例说明，Agent 的错误可能不是查询能力不足，而是把「当前应用值」误当成「历史业务设定值」。企业上下文确实会影响答案质量。

但 91% 不能直接外推到所有企业环境，原因有四点：

- 这是厂商设计并在特定环境中执行的测试。
- 测试使用虚构的英国能源企业 Calderwick Energy。
- 两个对比 Agent 没有公开名称，官方文章也没有披露任务总数。
- 测试面向已经积累大量 Workspace 知识的成熟部署；在新部署中，或问题仅靠表结构即可回答时，Agent 之间的差距可能更小。

更合理的看法是：这套基准证明了上下文机制的潜在价值，同时也提示了它成立的前提。企业需要积累足够多、质量足够高、权限清楚且有人持续治理的知识资产。

## 八、落地评估：真正需要建设的五项能力

1. 知识 Owner 与口径裁决机制

Metric View、Domain、Page 和认证资产都需要明确责任人。业务口径变化时由谁更新，跨部门冲突由谁裁决，必须在上线前进入治理流程。

2. 历史资产的质量治理

把历史 SQL 和 Notebook 变成可学习来源之前，需要识别复制资产、废弃分析和失效口径。否则，检索与排序能力越强，旧知识也可能传播得越快。

3. 面向运行过程的评估指标

除答案准确率外，还应持续观察冲突消解失败率、澄清触发率、错误 Snippet 的审核成本，以及不同业务域的知识新鲜度。公开资料对长期运营效果披露有限，企业需要建立自己的度量体系。

4. 贯穿调用链的权限与审批

用户权限、Agent 可用资产、MCP 工具权限和外部系统身份需要一致。读操作、写操作与无人值守任务应采用不同控制策略，不能用一次界面确认替代完整业务审批。

5. 回到业务结果的核验机制

分析报告、工具回执和业务结果应分开记录。只有原系统的状态变化和最终业务指标能够证明任务是否真正完成。

## 九、写在最后

Databricks Genie 把企业 AI 的竞争焦点向前推进了一步：模型能力仍然重要，但决定答案能否进入生产环境的，往往是模型之外的上下文、治理与权限体系。

Ontology 负责让企业知识可组织、可追溯、可选择，领域 Agent 负责把知识用于具体调查，MCP 与 Apps 则把分析连接到实时系统和业务动作。三层组合起来，才构成从提问到行动的完整路径。

企业最终需要的，不是一个看起来更懂业务的聊天入口，而是一套每个判断都有依据、每个动作都有权限、每个结果都能核验的工作系统。

AITutor 福利：AITutor 每个人的 AI 原生学习伙伴，业界最丰富 AI 实践和案例，4600+ 门多模态 AI 课程、7×24 小时 AI 导师已全面开放，快来免费体验吧。

- 打开 AITutor，新一代 AI 原生学习伙伴：www.aiaitutor.com
- 在首页输入「你想学习的AI知识」，就能看到更详细、更丰富的案例
- 包含图文、视频、播客、闪卡、代码、测验等 9 种学习模态

扫码直达官网：

![图片](https://mmbiz.qpic.cn/mmbiz_png/AfenQl31KSl6ygicb8XDGrAhyEcxua8DDTuhwc87huGeoPuTt6oQoZczEOw3IUwPicvFKgFIjSoMZs33iccqWwfTszxBeXymMa1KibmtQBAeiaLs/640?wx_fmt=png&from=appmsg&watermark=1&tp=webp&wxfrom=5&wx_lazy=1#imgIndex=1)

十、加我微信

扫码加我👇有很多不方便公开发公众号的我会直接分享在朋友圈，欢迎你扫码加我个人微信来看👇

![图片](https://mmbiz.qpic.cn/mmbiz_jpg/9TPn66HT932CA5vRKoEicwdIRpxfia2HPNKQIQ2zDewhkTg0AvajwLYcvlsJC3Dsa28Gjq3wIVpPichA8loOTfPRw/640?wx_fmt=other&from=appmsg&wxfrom=5&wx_lazy=1&wx_co=1&tp=webp)

加星标★，不错过每一次更新！

⬇戳”阅读原文“，立即体验 AITutor

#迭进#AIEvoLoop#Ontology#本体#AITutor#AI学习#AI
