---
schema_version: 1
article_uid: meituantech:2026-11-26:1b4473ac
account: meituantech
article_title: 从模仿到自我纠错：Keeta客服模型的RSI实践
published_at: '2026-11-26T10:00:00+08:00'
source_url: https://tech.meituan.com/2026/11/26/Agent-RSI-practice-in-meituan.html
source_kind: official
article_path: accounts/meituantech/articles/2026-11/2026-11-26-从模仿到自我纠错-keeta客服模型的rsi实践-1b4473ac.md
topic: agent-engineering
topic_title: Agent 工程化与上下文工程
analyzed_at: '2026-12-15T20:40:00+08:00'
ingested_at: '2026-12-15T20:31:03+08:00'
analyzer: workbuddy-manual-init
summary: Keeta 客服模型的 RSI 难点不在“学”而在“判”与归因：剔除工具/SOP 问题、按事发 SOP 构造修复、OPSD 后五轮迭代，31B 模型 Bad Case 率降至线上强模型一半以下。
key_points:
- RSI 先判对错、归因定责，把工具/SOP 错误剔出模型训练目标；OPSD 用巡检归因作为特权信息。
- 冷启动模拟通过率从 79.0% 提升至 93.0%，但 Bad Case 6.42% 反高于基线/强模型，说明单一通过率会误导。
- 五轮迭代后 31B 模型 Bad Case 率降到线上强模型一半以下，线上满意度小幅超过线上强模型。
claims:
- key: c1
  kind: data
  statement: Keeta 客服模型经过五轮迭代后，31B 模型 Bad Case 率下降到线上强模型的一半以下，线上满意度小幅超过线上强模型。
  evidence: 摘要与“效果”章节给出迭代轮次和对比结论；正文说明目标是后训练中等规模自研模型替代闭源强模型。
  confidence: medium
  scope: Keeta 外卖售后客服 Agent
  relation: new
  targets: []
  note: 厂商/团队自报，缺少独立审计。
- key: c2
  kind: conclusion
  statement: RSI 的关键在于“判”：先通过巡检证据确认失败，再做归因定责，把工具调用或 SOP 问题剔除，只让模型学习自己的错；修复构造按事发时 SOP 并混合多个 SOP 版本训练，OPSD 特权信息来自巡检归因。
  evidence: 文章摘要明确“难点不在学，而在判”，正文第 2-3 节列出两阶段闭环、巡检、归因、修复构造、OPSD 与修复数据选择。
  confidence: medium
  scope: 生产客服 Agent 自进化
  relation: new
  targets: []
  note: ''
- key: c3
  kind: conclusion
  statement: 仅看模拟测试通过率会误判模型质量：冷启动后模型模拟通过率从 79.0% 升至 93.0%，但巡检 Bad Case 率 6.42% 反而高于未训练基座 5.59% 和线上强模型 4.60%，线上满意度低 4.57 个百分点；因此上线需离线巡检综合分与真实缺陷分布共同把关。
  evidence: 正文效果段落给出上述数字；第 4 节描述模拟测试与离线巡检综合分两道关。
  confidence: medium
  scope: 客服 Agent 上线评估
  relation: new
  targets: []
  note: 数字为团队报告，评测集口径未在摘要展开。
claim_effects:
- key: c1
  relation: new
  claim_id: C-024
  targets: []
- key: c2
  relation: new
  claim_id: C-025
  targets: []
- key: c3
  relation: new
  claim_id: C-026
  targets: []
open_questions:
- 更多业务场景、长期漂移与成本数据待验证；论文为自报结果，需独立复现。
---

## 文章速览

- **研究问题 / 背景**：线上客服 Agent 依赖闭源强模型成本高且不完全可控；团队希望后训练中等规模自研模型，并让它基于真实线上失败持续改进。
- **方法与材料**：Keeta 客服 RSI 实践，包括两阶段闭环、归因、修复构造、OPSD、模拟测试、离线巡检综合分和五轮迭代效果。

## 核心观点与论证

作者指出自改进首先不是“怎么训”，而是“怎么判”：判断错没错、错在谁、按哪版规则算错。哪怕模型回答看起来合理，如果问题来自工具故障或过时 SOP，就不应拿来做模型训练样本。流程是：上线服务 → 巡检用证据确认失败 → 归因定责（区分模型、工具、SOP）→ 修复构造（沿用事发时 SOP 并混合多个版本）→ 在线自蒸馏 OPSD（用巡检归因信息作为特权信息）→ 评估上线，形成循环。文章还强调热启动的模拟通过率与真实 Bad Case 可能背离，需离线巡检综合分把关。

## 关键结论、数据与事实

- 五轮迭代后：31B 模型 Bad Case 率 < 线上强模型一半，线上满意度略超后者。
- 冷启动：模拟通过率 79.0%→93.0%，但 Bad Case 6.42% 高于基座 5.59%、强模型 4.60%，线上满意度低 4.57 个百分点。
- 方法：工具/SOP 错误剔除、按事发 SOP 修复、OPSD、模拟+离线巡检综合评估。

## 对团队 / 业务的启示

线上 Agent 做数据飞轮前，必须先有可信的故障巡检与归因系统，否则会把工具/SOP 问题错误灌进模型。训练侧可借鉴“只改第一个错误决策、混合 SOP 版本、特权信息”等做法；上线门禁要以真实缺陷率/满意度为主，不只看模拟通过率或训练指标。

## 局限、争议与待验证

文章为团队实践报告，评测集构成、样本量、长期线上漂移、成本收益和模型泛化边界未在摘要完整给出；31B 模型部署成本相对闭源强模型的具体降幅也需核对原文。OPSD 的特权信息设计依赖高质量归因，归因误差会传导到训练数据。

## 关联阅读

与 [Agent 工程化与上下文工程](../README.md) 的评测、失败闭环和训练数据主题相关；可与美团 Agent 评测白皮书、阿里 RSI/Verifier 实践互参。
