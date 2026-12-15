---
schema_version: 1
article_uid: jiagoux:2023-04-23:954a5490
account: jiagoux
article_title: ES 不香吗，为啥还要 ClickHouse？
published_at: '2023-04-23T22:28:00+08:00'
source_url: https://mp.weixin.qq.com/s?__biz=MzAwNjQwNzU2NQ%3D%3D&idx=1&mid=2650381947&sn=a0feef28610a2abd38e538aecbcbade3
article_path: accounts/jiagoux/articles/2023-04/2023-04-23-es-不香吗-为啥还要-clickhouse-954a5490.md
topic: architecture-practice
topic_title: 架构设计与工程实践
analyzed_at: '2026-12-16T01:50:00+08:00'
ingested_at: '2026-12-16T02:40:58+08:00'
analyzer: workbuddy-auto-batch
summary: 本文围绕《ES 不香吗，为啥还要 ClickHouse？》梳理相关概念与实践：ES是最为流行的大数据日志和搜索解决方案，但是近几年来，它的江湖地位受到了一些挑战，许多公司已经开始把自己的日志解决方案从ES迁移到了Clickhouse，这里就包括：携程，快手等…
key_points:
- ES是最为流行的大数据日志和搜索解决方案，但是近几年来，它的江湖地位受到了一些挑战，许多公司已经开始把自己的日志解决方案从ES迁移到了Clickhouse，这里就包括：携程，快手等公司。
- 搜索的核心技术是倒排索引和布隆过滤器。
- Clickhouse同时使用了日志合并树，稀疏索引和CPU功能（如SIMD单指令多数据）充分发挥了硬件优势，可实现高效的计算。
claims:
- key: c1
  kind: practice
  statement: ES是最为流行的大数据日志和搜索解决方案，但是近几年来，它的江湖地位受到了一些挑战，许多公司已经开始把自己的日志解决方案从ES迁移到了Clickhouse，这里就包括：携程，快手等公司。
  evidence: 原文摘录：“ES是最为流行的大数据日志和搜索解决方案，但是近几年来，它的江湖地位受到了一些挑战，许多公司已经开始把自己的日志解决方案从ES迁移到了Clickhouse，这里就包括：携程，快手等公司。”
  confidence: low
  scope: 《ES 不香吗，为啥还要 ClickHouse？》主题范围
  relation: new
  targets: []
  note: 自动批处理从原文关键句抽取，待人工复核论证强度与时效。
claim_effects:
- key: c1
  relation: new
  claim_id: C-200
  targets: []
open_questions: []
---

## 文章速览

- **研究问题 / 背景**：本文标题为《ES 不香吗，为啥还要 ClickHouse？》（发布日期 2023-04-23），收录于架构师合集；自动批次基于原文正文抽取主题与关键句。
- **方法与材料**：原文主要章节：Clickhouse、Clickhouse、Clickhouse、、Clickhouse、Clickhouse、Clickhouse、Clickhouse、Clickhouse、Clickhouse。

## 核心观点与论证

ES是最为流行的大数据日志和搜索解决方案，但是近几年来，它的江湖地位受到了一些挑战，许多公司已经开始把自己的日志解决方案从ES迁移到了Clickhouse，这里就包括：携程，快手等公司。

搜索的核心技术是倒排索引和布隆过滤器。

Clickhouse同时使用了日志合并树，稀疏索引和CPU功能（如SIMD单指令多数据）充分发挥了硬件优势，可实现高效的计算。

## 关键结论、数据与事实

- ES是最为流行的大数据日志和搜索解决方案，但是近几年来，它的江湖地位受到了一些挑战，许多公司已经开始把自己的日志解决方案从ES迁移到了Clickhouse，这里就包括：携程，快手等公司。
- 搜索的核心技术是倒排索引和布隆过滤器。
- Clickhouse同时使用了日志合并树，稀疏索引和CPU功能（如SIMD单指令多数据）充分发挥了硬件优势，可实现高效的计算。
- ES通过分布式技术，利用分片与副本机制，直接解决了集群下搜索性能与高可用的问题。

## 对团队 / 业务的启示

原文围绕该主题给出的原则、方案或实现要点见上；应用时应结合团队技术栈与业务风险验证其适用条件，不宜直接照搬示例配置。此部分为自动批处理生成的阅读提示，非原文额外结论。

## 局限、争议与待验证

本分析由自动批处理从原文关键句抽取生成，未做人工逐段复核；文章发布日期较早，所涉组件版本、性能数字与最佳实践可能已变化，结论强度和适用范围需回原文核验。

## 关联阅读

属于 [架构设计与工程实践](../README.md)；同批次自动归档文章可在该专题文章清单中互参。
