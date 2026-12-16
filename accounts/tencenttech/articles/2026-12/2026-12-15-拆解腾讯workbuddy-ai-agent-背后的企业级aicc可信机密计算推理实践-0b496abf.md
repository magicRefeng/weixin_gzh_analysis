---
schema_version: 1
article_uid: tencenttech:2026-12-15:0b496abf
account: tencenttech
title: 拆解腾讯WorkBuddy：AI Agent 背后的企业级AICC可信机密计算推理实践
source_url: https://mp.weixin.qq.com/s?__biz=MjM5ODYwMjI2MA%3D%3D&idx=1&mid=2649812201&sn=226122852dd68a08a44d2f2d4f7a39ce
published_at: '2026-12-15T17:34:41+08:00'
collected_at: '2026-12-17T06:34:54+08:00'
archived_at: '2026-12-17T06:35:18+08:00'
author: 腾讯技术工程
digest: 3 个实践案例与 5 个使用技巧，带你最短时间看懂并用上 AICC
content_hash: sha256:6c6cdbce87bacccffd08629f9af1a211da84aba6c9d9853a6cc530a8e3d4fa0b
short_hash: 0b496abf
repost_of: null
---

![图片](https://mmbiz.qpic.cn/sz_mmbiz_gif/j3gficicyOvasVeMDmWoZ2zyN8iaSc6XWYj79H3xfgvsqK9TDxOBlcUa6W0EE5KBdxacd2Ql6QBmuhBJKIUS4PSZQ/640?wx_fmt=gif&from=appmsg#imgIndex=0)

作者：孔德远，WorkBuddy 产品专家

导语：AI 早已不只是“能聊天”——2026 年 3 月起，Agent 就已进入真实业务“干活”，这一阶段至今已持续大半年。当 AI 开始处理真实业务数据，个人/企业的担心也从“说错话”变成“做错事”“数据被看到”。一线最常被问到四个问题：AI 可信机密计算是什么？和普通模型差别在哪？这么多模型怎么选？如何接入业务侧自己的模型？

本文按这四问展开——原理、对比、选型、接入，再加 3 分钟上手、3 个实践案例与 5 个使用技巧，带你最短时间看懂并用上 AICC，欢迎查阅。

## 一、企业用 AI 处理敏感数据的痛点

## 1.1 一线最常问的四个问题

在和外部企业客户、内部业务团队的大量交流中，我们发现大家的关切其实高度集中在同一件事上：数据交给 WorkBuddy 之后，谁能看到、能不能管住、怎么向安全团队交代。拆开来看，主要是四类：

● 安全顾虑：未公开的经营数据、合同、核心代码交给云端模型推理时，中间环节是否可见、日志里留了什么。

● 模型怎么选：列表里模型这么多，带 AICC 后缀的和普通模型该怎么选，是不是只有带 AICC 的才“安全”。

● 自有模型诉求：业务团队自建或采购的模型，能不能只给自己用、又统一管起来。

● 可验证性要求：怎么向安全、合规部门证明这次推理确实受保护。

这正是本文想归纳回答的四个问题。

先给一个前提，后面所有讨论都建立在它之上：WorkBuddy 企业版对所有模型提供的是同一套安全体系（见 2.5 节）——数据不留存、不训练，传输加密、租户隔离、权限管控、审计留痕，以及沙箱、DLP、内容安全等纵深防护。普通模型不是“不安全”的版本；AICC 是在这套共同基线之上，为高敏感数据额外增强的一层机密计算保护与可验证证据，是加分项，不是及格线。所以下面要回答的不是“要不要换一个安全的模型”，而是“这段数据需要哪一档保护”。

同时，我们也发现了几个共性的痛点：

● 不可能三角：敏感业务（经营分析、AI Coding）想用公有云的模型和算力，又要满足数据安全和监管合规；如果自建算力，利用率和运营成本又会大幅上升。

● 推理过程是“黑盒”：传输加密只保护“路上”。传统方案里，数据到达推理服务后，会以明文形式出现在内存、显存、KV Cache 和日志中，特权账号登录、容器逃逸、明文落盘都可能成为泄露口。AICC 技术材料把这类风险归纳为 7 类关键攻击面（T01–T07）。

● 高敏感场景需要“可验证”：平台承诺“不留存、不训练”是行业通行底线，但对高敏感数据，客户的安全团队还会追问一句“怎么证明”，希望有技术手段把承诺变成可核验的事实。

● 不会选模型：普通用户挑模型，习惯看“快不快、强不强、贵不贵”，很少意识到“这段内容该交给哪类模型”本身就是一道选择题。

## 1.2 从“制度保障”到“技术证据”

用寄快递打个比方：

维度

所有模型共同具备

AICC 额外增强

像什么

封好的信封：路上加密，到站后按权限拆封、用完即毁

保险箱：钥匙只在寄件人和收件人手里，房间还要经第三方验收

传输链路

TLS 1.2+ 加密

TLS 1.2+ 之上，再叠加端到端加密（应用层字段级加密）

推理节点

受权限、隔离与审计约束的推理服务

仅在经远程证明的可信执行环境（TEE）内解密，“密文进、密文出”

平台与运维

依靠权限、制度与承诺约束

技术上不可见：云服务商与运维人员也无法访问用户明文

安全凭据

合规评估、合同与承诺

再加可独立验证的远程证明报告

先说清楚：两类模型都在同一套安全体系内，都是安全的。差别是 AICC 在常规保护 之上，再叠加一层机密计算保护，并把“看不到”从制度承诺变成密码学可以验证的事实——是加分项，不是及格线。

## 二、TC-AICC：让推理数据“可用不可见”

## 2.1 设计逻辑

AICC（AI Confidential Computing，AI 机密计算）是面向 AI 推理、训练等场景的云安全技术方案：基于可信执行环境、远程证明等机密计算技术，在 AI 处理全链路中为数据提供“使用中”的加密保护。TC-AICC（TC = Tencent Cloud 腾讯云；AICC = AI Confidential Computing，AI 机密计算）是这套方案在腾讯云的实现，目前已在 WorkBuddy 落地。一句话概括：

AICC = 可信执行环境（TEE） + 端到端加密 + 远程证明

![图片](https://mmbiz.qpic.cn/mmbiz_png/KVER9adz904Eib9sju3DickR4cwhXfsq6J5lJO2Xw8Hhia8X8IezrPXIVBBWB1C6DXqN2yPcpwVMNG9JqHFGbXDoD1w1Wvz2b26uLS2UiavdHX8/640?wx_fmt=png&from=appmsg#imgIndex=1)

● 可信执行环境（TEE）：基于可信硬件构建的隔离区，通过内存、显存加密和访问控制，让边界外的主体无法读取或篡改其中的数据，解决“机密性”。

● 端到端加密：WorkBuddy 客户端通过 AICC-SDK 对请求做字段级加密，密钥不向中间链路开放，网关、路由、日志系统拿到的都只是密文，解决“中间环节可见”。

● 远程证明：推理节点出具由硬件信任根签名的证明报告，载明身份、启动状态与软件度量值；验证通过才释放密钥、建立安全信道，解决“怎么证明”。

三者互为前提、层层门控：完整性（远程证明）用来证明隔离性（TEE）与机密性（端到端加密）确实生效；先验证环境，再释放密钥，明文只存在于已证明的边界内。

![图片](https://mmbiz.qpic.cn/sz_mmbiz_png/KVER9adz904tviaP7trh6vibRy4CiaHtWAXFGhJVwMNYicpICk0LXpF7UvYibmAuuyWkjBNKeH7ZUibXYICQF9lI5KPgKMSAKb7QGpRbWXsYqrnl0/640?wx_fmt=png&from=appmsg#imgIndex=2)

## 2.2 核心特性

○ 明文只在隔离区内短时存在：提示词与模型响应仅在客户端本地、以及经远程证明的 TEE 隔离区内短时解密用于推理，其余节点均为密文；明文、密钥不落盘。

○ 先验证、再给钥匙：节点符合可信基线才允许准入，启动后每分钟检查上报，安全报告可追溯 30 天（AICC 技术材料口径）。

○ 抗“先窃取、后解密”：密钥协商融合经典椭圆曲线（X25519）与后量子密码（ML-KEM-768）混合算法，任一算法未被攻破，共享秘密即安全。

○ 请求级密钥隔离：每次请求派生独立数据密钥，请求与响应使用不同方向的密钥，绑定会话与时间窗，不可复用。

○ 密钥由企业掌握：KMS 支持国密、RSA 与客户导入密钥（BYOK），凭据可由 SSM 托管并定期轮转。

○ 支持国产化：除 GPU 机密计算方案外，还提供裸金属 TPM 可信方案，支持国产 TPM 与国产加速卡。

○ 权威评价：2026 年 10 月 15 日，中国信通院发布“企业级大模型推理安全成熟度”检验结果，腾讯云 TC-AICC 可信计算获评最高级“引领级”。

## 2.3 组成拆解：一次 AICC 请求经过了什么

一次 AICC 推理请求/
├── 客户端（WorkBuddy · 用户可信域）
│ ├── AICC-SDK # 字段级加密 Prompt，校验远程证明报告
│ └── 明文只在本地 # 明文、密钥不落盘
├── 控制面（腾讯云）
│ ├── AICC-Service # 安全会话 / 远程证明 / 密钥协商
│ └── KMS + SSM # 数据密钥托管与凭据轮转，支持国密 / BYOK
├── 中间链路
│ └── 网关 · 路由 · 日志 # 只经手密文，看不到内容
└── TEE 推理节点（腾讯云安全推理区）
 ├── AICC-Agent # 启动验证 + 运行时度量上报
 ├── 安全镜像 # 封禁 SSH 等登录方式、网络白名单、LUKS 磁盘加密
 └── SGLang / vLLM # TEE 内解密 → 推理 → 加密返回

![图片](https://mmbiz.qpic.cn/mmbiz_png/KVER9adz906rTNKHKibHwSnBolRicLUFicTGTap0parvWSHFa2xCI2b0R6kbjhZwf0l9UQv8FD9UBBUeZ5ianyL2GejwK7cn14lRWSp2ZTxmLeQ/640?wx_fmt=png&from=appmsg#imgIndex=3)

## 2.4 AICC 模型和列表里的其他模型，差别在哪

打开 WorkBuddy 的模型列表，你会看到 Hy、GLM、Kimi、DeepSeek 等模型，以及带“AICC”后缀的模型（如 GLM-5.2 AICC）。客户端对 AICC 模型的定位是：“基于机密计算技术的隐私增强版，适用敏感数据处理的专属模型”。它们的差别不在“聪不聪明”，而在“推理时谁能看到你的数据”：

对比项

普通模型（如 GLM-5.2）

AICC 模型（如 GLM-5.2 AICC）

数据使用承诺

推理用完即删、不留存、不训练

同样具备

传输加密

TLS 1.2+

TLS 1.2+ ＋ 端到端加密

推理环境

常规推理集群

经远程证明的 TEE 推理节点

谁能看到明文

推理链路（受权限、隔离与审计约束）

仅你的客户端和 TEE 推理节点

可验证凭据

合规评估 + 合同承诺

合规评估 + 合同承诺 + 远程证明

消耗倍率（客户端显示）

0.79x（GLM-5.2）

GLM-5.2 AICC 1.58x｜GLM-5.3 AICC 1.38x｜Deepseek-V4.1-Flash AICC 0.22x

更适合

公开资料、通用写作、日常问答

未公开经营数据、核心代码、合同、客户与人事信息

一句话理解：两类模型都安全、都遵守不留存不训练；AICC 的增量是把“不看”做成技术上看不到、而且能证明，给高敏感数据多一层可验证保护。

## 2.5 放到全局看：WorkBuddy 的安全体系

AICC 解决的是“推理时数据被看到”这一个环节。WorkBuddy 企业版的安全是一整套体系：以“可控、可溯、可管”为目标，围绕企业最关心的四个问题，构建“事前识别、事中拦截、事后恢复、全程留痕”四道防线。

![图片](https://mmbiz.qpic.cn/mmbiz_png/KVER9adz906kaj0xaQLxibg1h6rWaiaMNFg7BHqRiaAy0b4TibibzJNIlecq9q2Ll5kLKcNoGZNStSGLqVz4fsQWXVwCvvDibNKbkSaVNZiar6CQcU/640?wx_fmt=png&from=appmsg#imgIndex=4)

![图片](https://mmbiz.qpic.cn/mmbiz_png/KVER9adz904Za5BBiaguKQSBQbZEWGibu9XU5pDN18wMJPkibZx487esvpCaZ8zeedbicYgYbcqEicpV0gf78ia7aJDExBKYjia1TxbuyR7qjicSKZo/640?wx_fmt=png&from=appmsg#imgIndex=5)

企业/个人关切

风险本质

WorkBuddy 的核心能力

会不会失控，背着我干坏事？

越权、恶意访问与失控

系统原生沙箱，工作目录外默认不可写；本地 SDK + 云端引擎双重命令行为检测；Skill 安装前静态 + 动态检测，覆盖 6 大类 19 种风险；AIGC 三道递进内容防线；MCP 与自定义模型出站可经 AI Agent 安全网关防护

会不会乱删我的东西，能拿回来吗？

数据完整性与可恢复

每轮修改前自动备份；删除先进回收站；批量操作超阈值暂停确认；整轮任务一键回滚

我能知道它做了哪些事吗？

审计与取证

拦截与放行统一记录，拦截原因可解释，审计记录可导出。

会不会泄露我的数据和隐私？

数据资产与敏感数据防护

租户隔离；连接器（MCP）调用在客户端本地执行、业务数据不经腾讯后端；DLP 在输入框、工具返回、数据外发三个入口本地识别并加密或拒绝；TC-AICC 可信计算；全链路 TLS 1.2+

![图片](https://mmbiz.qpic.cn/mmbiz_png/KVER9adz905rw4zfQdXtiaibGTxwrVIAKUibBKoThjCWLKGm334LBPkyk4I7MlNWVm9sZ0cKdjUicftGcOBia3mWUduh4wSJ2a86jjShiajaSN8Ik/640?wx_fmt=png&from=appmsg#imgIndex=6)

在此之上，还有三层保障：

○ 合规背书：WorkBuddy 已通过 6 项第三方评估与认证，包括中国泰尔实验室政务领域智能体安全检验三级（最高级，依据 AIIA/T 0348-2026，证书 2026VK008476-V1，2026-11-04）、中国网络安全产业联盟（CCIA）智能体个人信息保护影响评估最高级评价、信通院可信 AI 智能助理可信能力评估（国内首批）、国家互联网应急中心大模型安全众测优秀产品等。

○ 数据使用五条承诺：推理只做运算、用完即删；模型侧不留存问答数据；不用客户数据训练或微调；不外泄给第三方；可签署数据安全与隐私合规协议作为合同附件。

○ 三种部署形态：企业旗舰版（SaaS）、企业专享版（VPC）、企业私有化版共享同一套安全基线，差异在隔离边界与运维主体；终端侧还可结合腾讯 iOA，做影子 AI 识别、Agent 数据防泄密等纵深防御。

普通用户可以在客户端“头像 → 设置 → 安全中心”里，看到沙箱、文件、命令、网络等安全配置。

![图片](https://mmbiz.qpic.cn/sz_mmbiz_png/KVER9adz904wgwSbWrVmQVWib2xQQQUyollmpdwYOlUZKIQC3icwIMibD0ibibuicJpzic1XWHRibia39ffmDOlv5I4O331hARyjlic1M1L3Ba84PZPia0/640?wx_fmt=png&from=appmsg#imgIndex=7)

基于AICC 可信 AI 机密计算，实现会话端到端加密，GPT隐私推理，全链路数据可用不可见，持续构建完整的端到端安全体系

![图片](https://mmbiz.qpic.cn/mmbiz_jpg/KVER9adz906ribGKGUS4RibWMavn7iavpyjOvR0D0UvpZePibxl2krYwJQdHBvL1BJIFANnMwibPQ7v4w69icHTm0ffz1SCEwCiaRABGoqrAdY58NE/640?wx_fmt=jpeg&from=appmsg#imgIndex=8)

## 2.6 谁在用：企业客户与高敏感场景

AICC 不是单独售卖的产品，而是 WorkBuddy 企业版里的一个模型档位。企业版已落地 50+ 行业，覆盖 50% 中国企业 500 强、60% 中国企业 100 强；开放平台汇聚 5 万+ 伙伴与开发者、20 万+ 上架 Skills。下图按行业展示当前在用企业（部分为集团下属主体，案例企业已脱敏，截至 2026-10-25）。金融、政务、芯片研发等高敏感行业的客户，会按数据分级在 AICC 模型、企业专享版和私有化形态之间选择。

![图片](https://mmbiz.qpic.cn/sz_mmbiz_png/KVER9adz907tPDn8djZ20nQmjYAUe9VVClXKUPYcKcyoHDzm7DKHqiaAPMfYibXpuW9HqicC37P1RR53USXttdrsSp2QaqChx3QRyUQQ9GFGrg/640?wx_fmt=png&from=appmsg#imgIndex=9)

## 三、快速上手：3 分钟用上 AICC 模型

接下来，我们用一个最常见的场景，带你一步步用上 AICC 模型，并亲眼看到“密文”。

## 3.1 前提条件

● 腾讯内部用户：日常使用的就是 WorkBuddy 企业版，登录客户端即可，AICC 模型以实际开放范围为准。

● 外部企业客户：使用 WorkBuddy 企业版账号登录（企业旗舰版已支持 TC-AICC；企业专享版已通过政务领域智能体安全检验三级，TC-AICC 支持以实际开放为准；企业私有化版推理在客户内网完成）。

● 企业管理员已向你所在的组织开放 AICC 模型。WorkBuddy 支持按企业组织架构控制不同模型的可见性，模型列表里看不到时，先找管理员。

# 使用入口
WorkBuddy 客户端 → 输入框右下角模型名称 → 选择带 AICC 后缀的模型

## 3.2 先学会选：选模型三问

先说清楚：普通模型同样安全，AICC 不是“安全版”，而是给高敏感数据多加一层保护的“增强版”。不知道该选哪个模型时，按顺序问自己三个问题，得出结论就停：

按顺序问

是

否

① 这段内容如果被第三方看到，会不会出事？（未公开经营数据、预算、客户名单、合同、核心代码、人事薪酬）

选 AICC 模型

，不用再往下问

看第 ② 问

② 所在行业或项目有明确的数据安全、监管合规要求？（金融、政务、央国企、芯片研发等）

选 AICC 模型

；数据与模型都不能出企业环境时，评估企业私有化版或接入自有模型（见 4.2.1）

看第 ③ 问

③ 只是公开资料、通用写作、日常问答，更看重速度和成本？

选普通模型

，按速度、能力和倍率挑选

拿不准就按敏感处理，选 AICC 模型

一句话：高敏感数据选 AICC 多一层保护，日常任务选普通模型同样安全；拿不准时，按敏感处理。

## 3.3 分步操作

第 1 步：打开模型列表，选择 AICC 模型

● 体验入口：WorkBuddy 企业版客户端 → 输入框右下角模型名称 → 选择带 AICC 后缀的模型。

● 点击输入框右下角的模型名称，在列表中选择带“AICC”后缀的模型（如「GLM-5.2 AICC」）。鼠标悬停可以看到说明：“基于机密计算技术的隐私增强版，适用敏感数据处理的专属模型”，消耗速度 1.58x 倍率。

![图片](https://mmbiz.qpic.cn/mmbiz_png/KVER9adz904TB8icLZsJcQVCkqTaMxP0MuibGSenbrkRd2GJshOt0shtsWZXo7SGJOH54yxaOr44IFQEYchlLsc3C8pMpVRZqIXUm6QBiaf6Sc/640?wx_fmt=png&from=appmsg#imgIndex=10)

第 2 步：照常提问

● 选好模型后，和平时一样输入任务，不需要改变任何使用习惯。下面是演示中用的 Prompt：

Prompt 输入：

团队正在研发代号 TC-AICC 的机密计算推理技术，通过使用可信执行环境、端到端加密、远程证明三大核心能力，全面保护 WorkBuddy 的数据安全与用户隐私，欢迎大家使用。
请帮我写封邮件发给老板同步下

● 回答完成后，消息底部会标注本次使用的模型，输入框右下角也会持续显示当前模型“GLM-5.2 AICC”。

![图片](https://mmbiz.qpic.cn/sz_mmbiz_png/KVER9adz904m2Ev4ednElP25ac9n28Hkmc7BjjvuBfMoTBOaOFJDYJib9xvWxEGicltDOlbfEykQ6mmDVrZPNDVrZjwsyq2uXRaXiccsFPfegU/640?wx_fmt=png&from=appmsg#imgIndex=11)

第 3 步：到企业控制台验证“密文”

● 腾讯内部个人用户：在「详细使用记录」里找到刚才的会话：产品为 WorkBuddy、模型列显示 GLM-5.2-Aicc，“提问”列是一串密文，看不到任何原文。

![图片](https://mmbiz.qpic.cn/mmbiz_png/KVER9adz906lRorMsLwpCHHB7NZhuY6dTfoMWJ4crTPibNJYTmCshvm7LF6QQecYb8fvuwKfkicXdVgS0N37T1sFtHVVnxA9ibiaU5Feiaaea6yU/640?wx_fmt=png&from=appmsg#imgIndex=12)

## 3.4 效果检测

用“验收三问”确认你真的用上了 AICC：

● 看模型：输入框右下角、回答底部是否都显示带 AICC 后缀的模型？

● 看记录：详细使用记录里，这次会话的提问是否为密文？

● 看证据：安全、合规部门需要更正式的证据时，可直接引用《TC-AICC 安全合规报告 v1.0》（腾讯云安全产品三部，13 页，含安全架构、可信执行环境、远程证明、密钥管理与合规总览），并配合控制台辅助测试完成验收；报告索取与我们联系即可。

## 四、实践案例：从个人到团队

本章每个案例都按 痛点 → 方案 → 参考案例 → 配置 → 验证 → 效果 → 避坑 组织，可以直接照着做。

## 4.1 个人场景

## 4.1.1 未公开经营数据分析：从输入到日志，全程只有密文

● 痛点：季度经营数据、预算、还没发布的项目进展，想让 AI 帮忙分析、写汇报，又担心内容在云端推理和日志中被看到。

● 方案：任务开始前，把模型切换为 AICC 模型；数据照常以文件或文字形式交给 WorkBuddy，使用习惯不变。

● 配置：无需额外配置，在模型列表中选择带 AICC 后缀的模型即可：

模型：GLM-5.2 AICC（以企业开放的 AICC 模型为准）
适用任务：经营分析 / 汇报撰写 / 邮件起草 / 合同审阅
建议：敏感任务新开会话，从第一句话就用 AICC

● 验证：Prompt 输入：

附件是本季度各业务线的收入与成本明细（未公开数据）。
请帮我：
1. 找出环比变化最大的 3 个业务线，并解释可能的原因；
2. 写一段 200 字以内的经营小结，适合发给老板。

● 效果：分析与写作体验和普通模型一致；同一句话，在普通模型和 AICC 模型下，各环节“看到的东西”完全不同。演示环境中，起草一封汇报邮件约 35 秒完成（演示数据）。

![图片](https://mmbiz.qpic.cn/sz_mmbiz_png/KVER9adz9046vOic4aAcGmWaxn8EyriadSJ8IyamYiaTMjwVOHr69qs7GTQ9mHZXJWQuIRmfTMj4jia4NtrrpsKl02e0Qltk4v5pFW9VD18icibwA/640?wx_fmt=png&from=appmsg#imgIndex=13)

● 避坑：

○ 同一会话里先用普通模型、再切到 AICC 模型，之前已经发给普通模型的内容不会被“追溯加密”。敏感任务请新开会话，从第一句话就用 AICC。

○ 模型标识、用量统计等元数据不在加密范围内，用于鉴权、计量与合规审计，这属于正常设计。

## 4.1.2 AI Coding：核心代码上下文不出安全域

● 痛点：AI Coding 会持续把代码上下文、设计资料带进多轮调用；对研发型企业来说，这些都是核心资产。

● 方案：在 WorkBuddy 的「开发」场景中选用 AICC 模型；IDE、CI/CD 等其他研发工具，可通过 AICC Proxy 安全代理免改造接入，代码审计模型同样可以接入 AICC。

● 参考案例：国内某领先的车规级智能汽车计算芯片及解决方案供应商，采用 AICC + HAI + GLM-5.2 构建 AI Coding 云端推理方案，通过客户内部安全与合规审批，正式投入研发场景使用；规模化使用后，长期算力成本显著降低（约 40%）。

● 配置：

WorkBuddy：切换到「开发」→ 模型选择带 AICC 后缀的模型
其他研发工具（IDE / CI）：通过 AICC-SDK 或 AICC Proxy 安全代理接入（需联系我们评估）

● 验证：Prompt 输入：

阅读当前工作目录下 src/scheduler 模块的代码，梳理任务调度的主流程，
指出 3 个潜在的并发风险，并给出修改建议（先不要改代码）。

● 效果：代码上下文以密文进出，只在 TEE 推理节点内短时解密；研发同学的使用方式不变。

![图片](https://mmbiz.qpic.cn/mmbiz_png/KVER9adz906dJibPQ9IYLPBwLTrMa0giboP7po0grqUicwxgrEfpHgeyzv8icIu7JzQiabO3k5kcaCnxq5BicjkYnU1bCibIfjqmia0QdSOlfnRCmz8/640?wx_fmt=png&from=appmsg#imgIndex=14)

● 避坑：

○ AICC 保护的是“推理过程”。代码仓库权限、密钥管理仍按研发安全规范执行，生产密钥不要贴进对话，交给 DLP 敏感信息保护处理。

## 4.2 团队场景

## 4.2.1 业务团队接入自有模型：只给本团队用

● 痛点：不少企业客户的业务团队已经有自建的行业模型，或单独采购的模型，希望在 WorkBuddy 里直接用；有的团队对公共模型仍有顾虑，更愿意用自己的模型。同时，这些模型只应该给本团队用，用量、内容安全和访问记录也要能管起来。

● 方案：联系我们评估后，按团队需求选择接入方式，再配合可见性和安全网关统一管控：

○ 自定义模型接入：企业旗舰版、企业专享版均支持接入自定义模型，接入后出现在模型列表的“自定义模型”分组中。

○ 按组织开放：按企业组织架构控制模型可见性，只让指定团队看到、用到。

○ 出站安全网关：结合腾讯云 AI Agent 安全网关，对自建模型的推理请求统一经网关转发，完成流量控制、Token 配额、内容安全与提示词注入防护。

○ 自有模型也能机密推理：TC-AICC + HAI 可信集群支持上传自建模型，选择完成后，模型调用同样发生在机密计算环境中。

● 参考案例：某手机头部厂商在新版操作系统中内置 AI 助手，采用 AICC + GPU + 自建模型实现端云协同的隐私保护推理，对标 Apple PCC。

● 配置：不推荐客户自行配置，由官方统一定义；有需求走评估流程即可。

![图片](https://mmbiz.qpic.cn/sz_mmbiz_png/KVER9adz905qGcj0pib4NuTnts852TnmYGbYVGkIZqUtlj5oghPqx2c7H4HicLuziasZJCEUfwqyhiacHPF3L9Qr74vqSRc5eNNndvLrgGORc1Y/640?wx_fmt=png&from=appmsg#imgIndex=15)

自有模型 AICC 接入申请评估（发给 WorkBuddy 团队 · dyuankong(孔德远)、安全团队 rainewang(王新宇)）：说明团队、模型来源、部署位置与期望的可见范围，我们会协同安全团队一起评估。配置入口：Admin 控制台 → AI 资产管理 → 模型配置及可见范围配置。

● 验证：接入完成后做三项检查：① 用本团队成员账号登录，“自定义模型”分组中能看到该模型，其他团队成员看不到；② 发起一次对话；③ 在安全网关侧确认这次请求已被统一管控。对话可用下面的 Prompt 输入：

请用三句话说明你擅长处理我们团队的哪些业务问题，并举一个例子。

● 效果：团队用上了自己信任的模型，企业管理员仍然掌握“谁能用、用了多少、调了什么”，不会出现游离在管控之外的“影子模型”。

![图片](https://mmbiz.qpic.cn/mmbiz_png/KVER9adz9057O1ibu2oGM9micFib4Eq6tGuI9zU1j01qjAT6ZtE95Ya0xrTEysQiagibqAX4vgDLaE2rTGb2d8ncdnqLgDIwj5BKDwGEsxdVl6xw/640?wx_fmt=png&from=appmsg#imgIndex=16)

## 五、五大使用技巧

## 5.1 按数据分级选模型 - 敏感用 AICC，日常用普通

核心原则：模型选择跟着数据走，而不是跟着习惯走。企业可以先把数据分成“公开 / 内部 / 敏感 / 机密”几档，再对应到模型（推荐做法，以企业数据分级制度为准）。

示例：

❌ 不好：所有任务都固定用一个模型，不管内容敏不敏感
✅ 好的：
- 公开资料、通用写作 → 普通模型（看速度与倍率）
- 内部资料、一般业务 → 普通模型，敏感片段先脱敏
- 未公开经营数据、核心代码、合同、客户与人事信息 → AICC 模型
- 数据与模型都不得出企业环境 → 评估企业私有化版

## 5.2 AICC 与 DLP 搭配 - 一个防“被看到”，一个防“不该给”

核心原则：AICC 保护的是“需要模型处理、但不想被别人看到”的数据；密钥、密码这类“根本不该交给模型”的数据，交给 DLP 敏感信息保护在本地识别后加密或拒绝。两者叠加，才是完整的数据防线。

示例：

❌ 不好：用了 AICC 模型，就把生产环境 API Key 直接贴进对话
✅ 好的：经营数据交给 AICC 模型处理；
 API Key 由 DLP 识别为敏感信息，以占位符进入上下文，执行工具时才在本地临时解密

## 5.3 管理员按组织开放 - 让敏感团队“默认就选对”

核心原则：与其要求每个员工都记住该选哪个模型，不如由管理员按组织架构开放模型，并通过模型白名单限定可用范围：财务、法务、核心研发等团队重点推荐 AICC 模型。

示例：

❌ 不好：全员开放全部模型，全靠员工自觉选择
✅ 好的：财务部 / 法务部 / 核心研发部 → 开放并推荐 AICC 模型
 其他部门 → 开放普通模型 + AICC 模型，按任务敏感度选择

![图片](https://mmbiz.qpic.cn/mmbiz_png/KVER9adz904N2iagBJ1jPibCiaLOlHiaeNibQibM7qq0kibywOBvBZ5bLibgsxRia0OvSEwFQcqjTncJAbkphgKicBOzceptdd8wdJ5uIT1LgibPslCjiag/640?wx_fmt=png&from=appmsg#imgIndex=17)

## 5.4 用详细使用记录做验收 - 让安全“看得见”

核心原则：上线 AICC 后，用一次真实对话加一张详细使用记录截图完成验收，作为内部安全评审的佐证材料；正式评审时，再补充 TC-AICC 安全合规报告。

示例：

AICC 验收记录
- 时间：2026-xx-xx
- 组织 / 账号：xx 部门 / xx
- 模型：GLM-5.2 AICC
- 详细使用记录提问：密文（附截图）
- 结论：通过

## 5.5 算好账再全量 - AICC 用在刀刃上

核心原则：AICC 模型的消耗倍率高于同源普通模型（客户端显示：GLM-5.2 为 0.79x；AICC 档位按所选模型，GLM-5.2 AICC 1.58x、GLM-5.3 AICC 1.38x、Deepseek-V4.1-Flash AICC 0.22x，以客户端实际为准）。敏感任务用 AICC，日常任务用普通模型，安全和成本都能兼顾。

示例：

❌ 不好：为了“安全”全员全量切 AICC，公开资料整理、日常闲聊也走 AICC
✅ 好的：敏感任务新开会话并选 AICC；任务结束后，日常任务切回普通模型

最后附一份 AICC 上线自检清单，供管理员参考：

○ 已确认企业版形态支持 TC-AICC（旗舰版已支持）。

○ 已按组织架构向敏感团队开放 AICC 模型，并配置模型白名单。

○ 已明确数据分级与“哪些任务必须用 AICC”的内部规范。

○ 已开启 DLP 敏感信息保护，密钥、凭据类设为强制加密或拒绝。

○ 已用一次真实对话完成详细使用记录密文验收，并留存截图。

○ 有自有模型需求的团队，已提交接入申请并规划安全网关。

## 六、一些心得启示

## 6.1 从“制度保障”到“技术证据”

过去企业选 AI 供应商，看的是资质和合同，这套制度保障依然重要。到了 AI Agent 时代，数据要交给模型“真实处理”，高敏感场景还需要能独立验证的技术证据。AICC 的价值，是在原有保障之上，把“我们不会看”变成“我们看不到，而且你可以验证”，多一份能拿去过评审的证据——而不是说原来的保障不够。

## 6.2 从“选最强的模型”到“选最合适的模型”

模型列表不是越靠前越好，也不是“只有 AICC 才安全”。所有模型都在同一套安全体系内；普通用户只要记住：高敏感数据选 AICC 多一层保护，日常任务选普通模型。把“选模型”变成一个和数据分级挂钩的简单动作，比让每个人都去理解 TEE、远程证明更重要。

## 6.3 从“安全拖慢效率”到“安全是敢用的前提”

很多团队不是不想用 AI，而是不敢把真正有价值的数据交给 AI。AICC、DLP、沙箱、审计这些能力叠在一起，解决的是“敢不敢用”的问题。只有敢把核心业务交给 AI，提效才会真正发生，企业也才能从“敢用”走向“放心用”。

![图片](https://mmbiz.qpic.cn/sz_mmbiz_gif/j3gficicyOvasVeMDmWoZ2zyN8iaSc6XWYj79H3xfgvsqK9TDxOBlcUa6W0EE5KBdxacd2Ql6QBmuhBJKIUS4PSZQ/640?wx_fmt=gif&from=appmsg#imgIndex=18)

![图片](https://mmbiz.qpic.cn/sz_mmbiz_gif/j3gficicyOvasVeMDmWoZ2zyN8iaSc6XWYjZ7Hx6Udjjk2BGLzC9ahJq7ibxDd1RGA0c9NYZc1husEsvb3tY4FcWPQ/640?wx_fmt=gif&from=appmsg#imgIndex=19)
