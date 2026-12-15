---
schema_version: 1
article_uid: dolphin07:2026-11-20:6ddf2126
account: dolphin07
title: Nexum AI Coding 技术分享：从设计思考到工程实践（附完整 PPT）
source_url: https://mp.weixin.qq.com/s?__biz=Mzg3NjgyODE2MQ%3D%3D&idx=1&mid=2247484521&sn=ad3cda3b2f80c2003f41eb7ab7ae5677
published_at: '2026-11-20T22:42:12+08:00'
collected_at: '2026-12-16T00:10:00+08:00'
archived_at: '2026-12-16T00:04:54+08:00'
author: Dolphin7
digest: ''
content_hash: sha256:14641fa8116083cc2a34384972a20defeeb68cce5c6c60a3d2ed4193fe10254f
short_hash: 6ddf2126
repost_of: null
---

最近在团队内部做了一次 AI Coding 技术分享，系统梳理了企业级 AI Coding 的设计思考、技术架构与工程实践。

这次分享以 **“从个人生产力到组织生产力”** 为主线，结合团队在真实研发任务中的探索，讨论如何通过研发规约、Workflow、Skills 与工程上下文，把个人经验转化为可复用的工程能力。本文以 Nexum 整理呈现相关架构与交互设计。

分享围绕三个问题展开：

-

• **WHY**：AI Coding 带来了哪些研发范式变化？企业落地面临哪些工程挑战？

-

• **WHAT**：如何通过 Workflow、Agent、Spec & Skills、Workspace & Handoff，支撑工程能力复用与多 Agent 协同？

-

• **HOW**：从一个 Task 出发，如何关联工程上下文、交接原生 Agent，并完成代码、产物与验证的交付？

此外，也介绍了 Agent Trace、评测与 Context 持续进化方面的设计探索。

下面按原始顺序展示本次分享的 **全部 11 页材料**。希望能给同样探索企业级 AI Coding 的团队提供一些参考。完整 PPT 的领取方式见文末。

![20-探索/内容运营/dolphin/assets/nexum-ai-coding-20261120/public-share-20261120/01.png](https://mmbiz.qpic.cn/sz_mmbiz_png/YHbh2NH4HBNY8sR5xzrLKsteOwjqnbQb2w1h1ejvX3RmOSP8aic61HPQ2gLFiapibUP8Pt131lCXTP2zbwwXYYCdnCIRLib9TQKkGibcCCLr0bVM/640?from=appmsg&amp;watermark=1#imgIndex=0)

## 01 · WHY｜核心矛盾与研发范式变化

从个人提效、工程经验、Agent 自主性与分散执行出发，梳理组织协作、能力复用、交付治理与持续改进的工程要求。

![20-探索/内容运营/dolphin/assets/nexum-ai-coding-20261120/public-share-20261120/02.png](https://mmbiz.qpic.cn/sz_mmbiz_png/YHbh2NH4HBOW81W8KYGdBMSUHcFZ7XZLHY7toA4smTibIWAD3x2dSdPtMyFHOb5yiaFiassOFicVWANZwXHscY8THDBTmsgWicHRSTiaho1iaKOqG4/640?from=appmsg&amp;watermark=1#imgIndex=1)

![20-探索/内容运营/dolphin/assets/nexum-ai-coding-20261120/public-share-20261120/03.png](https://mmbiz.qpic.cn/sz_mmbiz_png/YHbh2NH4HBMZibW4EbqAEjg4TH2Mo6GUMnnxU3XCX8l2n3nEnVSHd0kjGOZ3UZfFODFeNWJia25aMm8h6QQ7AeBbtsVa25iaROCJSKVxfvicwjI/640?from=appmsg&amp;watermark=1#imgIndex=2)

## 02 · WHAT｜总体架构与 Agent 协同

组织层管理共享能力与工程边界，执行端结合任务上下文自主行动。架构重点是连接配置、编排、执行与验证，保留原生 Coding Agent 的执行能力。

![20-探索/内容运营/dolphin/assets/nexum-ai-coding-20261120/public-share-20261120/04.png](https://mmbiz.qpic.cn/mmbiz_png/YHbh2NH4HBNr5iave5NuLwOKSOLiac20C6ico0hJ1xrQf7nDXqdNHVicevnF8iaib9DjTb04wqmSo53nbiaWcwnolPvgttl2U90faqZBmtnicGOsqgs/640?from=appmsg&amp;watermark=1#imgIndex=3)

![20-探索/内容运营/dolphin/assets/nexum-ai-coding-20261120/public-share-20261120/05.png](https://mmbiz.qpic.cn/mmbiz_png/YHbh2NH4HBPzJt9Cice4Ofc9icqaYnloAm6gnicSLf5HEKMNzMYLW0Szjic6FILiaibiblJHcY90B6LClicuzWlu74EQcdhaP7ZuEkV4LmJ73AO4nSQ/640?from=appmsg&amp;watermark=1#imgIndex=4)

## 03 · 工程能力｜Spec & Skills、Workspace & Handoff

Spec 明确任务目标与验收依据，Skills、Rules 和知识沉淀组织方法；Workspace 承载工程现场，Handoff 连接任务、上下文与原生 Agent。

![20-探索/内容运营/dolphin/assets/nexum-ai-coding-20261120/public-share-20261120/06.png](https://mmbiz.qpic.cn/mmbiz_png/YHbh2NH4HBO5XM52P5CmMlabb6rXRl6uMuQknXCE3IGHia1u8Oche87F06oAHFic5hw8Nd8icx8GibwyWicwx9gibjAj1VTYb8tGiac80o47Z0OlbA/640?from=appmsg&amp;watermark=1#imgIndex=5)

![20-探索/内容运营/dolphin/assets/nexum-ai-coding-20261120/public-share-20261120/07.png](https://mmbiz.qpic.cn/mmbiz_png/YHbh2NH4HBNZyfYaTYRbC8hTCYxzQeiaGSpskiaKEkOMoEbVRM7sJ3FpicZZSHl8qzickfelqKUrNHspzppnGjFA08Bh69MpIShksUor2Hrbwh0/640?from=appmsg&amp;watermark=1#imgIndex=6)

## 04 · 持续进化｜Metrics、Trace 与 Context Engineering

这一部分展示持续改进的设计框架：通过指标发现偏差，结合执行证据提出改进假设，再经过评测与对照验证调整工程资产。图中曲线、数值与时间轴均为示意。

![20-探索/内容运营/dolphin/assets/nexum-ai-coding-20261120/public-share-20261120/08.png](https://mmbiz.qpic.cn/mmbiz_png/YHbh2NH4HBNaXwHfXSRpxictRFsNMb01l8MKxib0uDbPfHhM6NhjEKYlUKkb5woKorEiczTlTxATRVd4bSXmpVic1efZXWZ0rvKriayd0OWfqsrQ/640?from=appmsg&amp;watermark=1#imgIndex=7)

## 05 · HOW｜从业务规则到任务交付

先结合演出自动下架场景，展示业务规则、代码与验证如何关联；再从 Task 视角介绍绑定规约、关联 Workspace、Handoff、产物同步与人工确认的操作路径。Nexum 界面与操作流程为示意。

![20-探索/内容运营/dolphin/assets/nexum-ai-coding-20261120/public-share-20261120/09.png](https://mmbiz.qpic.cn/sz_mmbiz_png/YHbh2NH4HBN3FmK8vxiaqNicmxukZFMrHwhqvegVGPT8sWiceohia4rbm8icUVoZmM6XHrujL9A2E4gUia1V2krsjicHic1XuLUa8TFXhkiccWezfM2c/640?from=appmsg&amp;watermark=1#imgIndex=8)

![20-探索/内容运营/dolphin/assets/nexum-ai-coding-20261120/public-share-20261120/10.png](https://mmbiz.qpic.cn/mmbiz_png/YHbh2NH4HBPTUP3KktjqiaUnBEKYtGibI8hkQPqcH0a28HZ9SxgcLJqibXuB75NkA7wvc8fJaQREVORg9p9lvMsK1GB0muRic0B10ACpFWnCPao/640?from=appmsg&amp;watermark=1#imgIndex=9)

## 06 · 总结｜从个人生产力到组织生产力

从一个真实任务开始，积累经过验证的工程方法，通过团队复用与反馈持续改进。

![20-探索/内容运营/dolphin/assets/nexum-ai-coding-20261120/public-share-20261120/11.png](https://mmbiz.qpic.cn/sz_mmbiz_png/YHbh2NH4HBNic7eVMtorDIWQzQsz9dLkx3mQ1Jzs9S2Tj7yic6jCZ1BicLJiccAGjHdHiblKKw9y6ktv8qLdxRDus5RsCiaiaYCqbdrtSiaXnSnicGCE/640?from=appmsg&amp;watermark=1#imgIndex=10)

## 写在最后

以上是本次 Nexum AI Coding 技术分享的完整材料。

这些内容来自团队在真实业务中的持续探索，包含已经实践的工程方法，也包含正在迭代完善的架构与交互设计。希望能和更多正在实践 AI Coding 的同行交流，尤其是 Workflow 编排、工程 Context、原生 Agent 集成与持续评测等方向。

**关注我，持续拆解企业级 Harness 的架构设计与工程实现。**

**需要本次分享的完整 PPT，欢迎关注并在评论区留言「AI Coding」。**

也欢迎分享你们团队在 AI Coding 落地过程中遇到的问题和实践经验，一起交流。
