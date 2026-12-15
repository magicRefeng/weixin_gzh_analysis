---
schema_version: 1
article_uid: jiagoux:2024-12-18:ae31c327
account: jiagoux
article_title: SpringBoot + MyBatis 实现号段模式的分布式ID~
published_at: '2024-12-18T22:26:25+08:00'
source_url: https://mp.weixin.qq.com/s?__biz=MzAwNjQwNzU2NQ%3D%3D&idx=1&mid=2650403997&sn=c0f28283d25fe8327df7f7d7f74b2820
article_path: accounts/jiagoux/articles/2024-12/2024-12-18-springboot-mybatis-实现号段模式的分布式id-ae31c327.md
topic: architecture-practice
topic_title: 架构设计与工程实践
analyzed_at: '2026-12-16T01:45:00+08:00'
ingested_at: '2026-12-16T01:35:52+08:00'
analyzer: workbuddy-manual-init
summary: 号段模式由发号服务从数据库批量取 ID 缓存本地，减少 DB 访问；适合中等并发、不想引入 Redis 等中间件的订单号等场景。
key_points:
- 号段模式每次从数据库取一批 ID 缓存到发号服务本地，降低每次请求访问数据库的压力，提高性能与数据库短时故障容错。
- 缺点是依赖数据库分配与可用性；文中给出 code_seq 表设计、prefix/seq 字段与 CodeHandler 并发缓存结构。
- 实现细节包括并发原子类/阻塞队列、缓存剩余不足阈值（UPDATE_THRESHOLD=0.9）时预加载下一批，避免发号抖动。
claims:
- key: c1
  kind: practice
  statement: 号段模式由发号服务每次从数据库 code_seq 表批量获取一段 ID 并缓存本地，消费时优先从本地号段发号，仅在缓存不足时访问数据库；文中用 prefix 区分业务前缀、seq 记录当前序列，并在代码中以并发集合/阻塞队列缓存，缓存使用超过 UPDATE_THRESHOLD=0.9 等阈值时触发预加载下一段。
  evidence: 文章“优缺点/应用场景/数据库设计/代码设计”给出 code_seq 表结构（env,prefix,seq,update_time）、CodeHandler 的缓存结构、UPDATE_THRESHOLD=0.9f 与预加载逻辑。
  confidence: medium
  scope: SpringBoot+MyBatis 实现号段模式分布式 ID
  relation: new
  targets: []
  note: 示例代码，非生产级验证。
- key: c2
  kind: conclusion
  statement: 号段模式的优点是显著减少数据库访问压力、提升性能并在数据库短时故障时仍可从本地缓存发号，也便于扩展分库分表；缺点是强依赖数据库，数据库故障或负载过高会直接影响发号服务；适合中等并发且不想引入 Redis 等额外中间件的场景（如订单号生成）。
  evidence: 文章 1.1/1.2 列出优点（减少数据库压力、提升可用性/容错、扩展性）与缺点（依赖数据库），第 2 节写明适用于中等并发、不想引入额外中间件的场景。
  confidence: high
  scope: 分布式 ID 方案选型
  relation: new
  targets: []
  note: ''
claim_effects:
- key: c1
  relation: new
  claim_id: C-005
  targets: []
- key: c2
  relation: new
  claim_id: C-006
  targets: []
open_questions:
- 服务重启浪费未使用号段、多实例并发分配冲突/空洞、数据库故障持续时长等边界未展开。
---

## 文章速览

- **研究问题 / 背景**：分布式系统中如何生成唯一 ID？号段模式如何落地，与 Redis 等方案相比适合什么场景？
- **方法与材料**：文章分析号段模式优缺点、应用场景，给出数据库表设计和 SpringBoot+MyBatis 代码示例（CodeHandler 缓存号段、预加载）。

## 核心观点与论证

号段模式的核心是“批量取号、本地缓存”：发号服务一次从数据库取出一个号段（如某个 prefix 对应的一段连续 ID）保存到本地，后续生成 ID 直接本地自增，不再每次访问数据库。文章给出 code_seq 表（env、prefix、seq、update_time），每个环境下不同 prefix 代表不同业务前缀；CodeHandler 使用并发集合保存可用前缀、阻塞队列缓存号段，并用原子状态控制在缓存低于阈值时异步预加载下一批号段，避免发号线程阻塞。文章也分析了该模式减少数据库压力、提升可用性和扩展性的优点，以及依赖数据库、数据库故障影响发号的缺点。

## 关键结论、数据与事实

- 核心机制：每次取一批 ID 缓存本地，减少 DB 访问。
- 表结构：code_seq(env,prefix,seq,update_time)，按 prefix 区分业务号段。
- 代码要点：ConcurrentSkipListSet/BlockingQueue 缓存、AtomicBoolean 控制加载、UPDATE_THRESHOLD=0.9 时预加载下一段。
- 适用：中等并发、不想引入 Redis 等额外中间件；优缺点含提升容错/性能与依赖数据库。

## 对团队 / 业务的启示

若团队已有数据库且并发量中等，号段模式实现简单、无需额外中间件；可采用双缓冲预加载避免取号毛刺，并给号段表加适当锁/乐观更新防多实例冲突。要接受号段空洞（重启/回滚可能浪费一段）与数据库依赖，规划数据库高可用和号段长度；高并发或跨多业务线时评估雪花/Redis/独立发号服务等方案。

## 局限、争议与待验证

示例未详细说明多实例并发抢号段时的原子性（DB 锁/版本号）、服务重启未用号段回收、号段耗尽后的降级与监控；未给出吞吐压测数据。“适合中等并发”缺少量化阈值，生产还需考虑 ID 长度/可读性、前缀耗尽、数据库切换等。

## 关联阅读

属于 [架构设计与工程实践](../README.md)；可与《分布式接口防抖》《全新的分布式锁，几行代码搞定》及分布式 ID 相关文章互参。
