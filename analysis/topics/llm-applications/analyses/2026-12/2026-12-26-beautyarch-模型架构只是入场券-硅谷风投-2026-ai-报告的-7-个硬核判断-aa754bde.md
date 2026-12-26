---
schema_version: 1
article_uid: beautyarch:2026-12-26:aa754bde
account: beautyarch
article_title: 模型架构只是入场券：硅谷风投 2026 AI 报告的 7 个硬核判断
published_at: '2026-12-26T08:00:00+08:00'
source_url: https://mp.weixin.qq.com/s/krw_bKwo3pKXoTgBIxODTw
article_path: accounts/beautyarch/articles/2026-12/2026-12-26-模型架构只是入场券-硅谷风投-2026-ai-报告的-7-个硬核判断-aa754bde.md
topic: llm-applications
topic_title: 大模型应用与企业落地
analyzed_at: '2026-12-26T10:50:00+08:00'
ingested_at: '2026-12-26T10:02:12+08:00'
analyzer: WorkBuddy 自动任务
summary: AI 应用的价值已从模型能力转向单位经济、行动层与 Outer Loop；企业落地应先把重试、人工兜底与 FDE 成本算进毛利，再用评测门禁支撑自有智能。
key_points:
- AI 的预算口径从软件 License 迁移到人力/外包/咨询预算，但除编码与客服外 ROI 尚未充分证明，40 万亿美元只是方向不是蛋糕。
- 开放权重模型占 Vercel 网关 Token 量 66% 但仅占支出 27%；自有智能应遵循 Route → Post-train → Optimize 三步，且先做 Evals 再谈自进化。
- AI 原生公司有两道鸿沟：PMF 与商业可行性；只算模型账单会误判毛利（示例：全口径毛利 40% vs 只看模型 88%）。
- 编码 Agent 拿下 Inner Loop，瓶颈移到评审、CI/CD、安全与回滚等 Outer Loop；企业评估 Agent 应看异常时能否停下、退回与说清审批归属。
claims:
- key: c1
  kind: conclusion
  statement: AI 原生公司的毛利优化不能只盯模型账单；把失败重试、评测、人工兜底与 FDE 持续交付全部计入后，单位经济可能远低于账面毛利，试点靠精英手工兜底会在放量时暴露亏损。
  evidence: 文章以向客户收费 100 元为例：模型 Token 与工具调用 12 元、重试与评测 5 元、20% 异常单人工兜底分摊 18 元、FDE 持续集成与调优 25 元，单均成本 60 元、毛利率 40%；只看模型与工具 12 元会误以为毛利 88%。并指出试点靠精英团队手工兜底掩盖失败率，放量后重试、人工复核和定制运维会吃掉毛利。
  confidence: medium
  scope: AI 原生产品的单位经济测算；示例为作者简化计算，非实际项目数据
  relation: new
  targets: []
  note: ''
- key: c2
  kind: conclusion
  statement: 企业构建自有智能的务实路径是先做 Route（动态路由）再对高频稳定可验证任务做 Post-train，最后 Optimize；更现实的优先级是先把企业知识、业务规则与工具权限接进上下文与 Harness，再建评测集，最后才考虑后训练。
  evidence: 文章引报告第 32 页三步路线 Route→Post-train→Optimize，并明确“没有评测门禁的自动回流，只会把线上噪声更快地写进模型”；提出三层优先级：第一层上下文与 Harness，第二层评测集与生产追踪数据，第三层只对高频、稳定、可验证任务做后训练。
  confidence: medium
  scope: 企业 AI 应用与自有模型建设路线；基于 Battery Ventures 报告转述与作者补充
  relation: supports
  targets:
  - C-003
  - C-006
  note: 与 C-003（分层评测体系驱动优化）、C-006（知识飞轮先沉淀再更新）方向一致，补充了企业“自有智能三步路线”与评测门禁先行的边界条件。
- key: c3
  kind: conclusion
  statement: 企业 AI 应用的瓶颈正从编码与生成能力转向 Outer Loop：版本控制之外的评审、测试、CI/CD、生产工程与安全，以及权限、审批、回滚、审计等治理能力；Agent 是否可上生产取决于异常时能否停下、退回并说清审批归属。
  evidence: 文章第六节引报告第 45 页区分 Inner Loop（理解设计、写代码、运行、调试、提 PR）与 Outer Loop（代码评审、测试、CI/CD、生产工程、安全），并称报告第 44 页列出的沙盒运行时、工具认证、持久化执行、可观测性、安全护栏决定 Inner Loop 能否进入生产；作者总结“少看连续生成多少字，多看异常时能否停下、退回、说清谁批准了哪一步”。
  confidence: medium
  scope: 企业 AI Agent 生产化评估；数据来自 Battery Ventures 报告 2026-12 版本与作者判断
  relation: new
  targets: []
  note: ''
- key: c4
  kind: data
  statement: Vercel AI Gateway 2026 年 11 月活动数据显示，开放权重模型占总 Token 量 66%、Token 支出 27%，闭源模型占 Token 量 34%、支出 73%；Top 20 开放模型榜单中 17 个来自中国实验室，3 个为 NVIDIA Nemotron 系列。
  evidence: 文章第三节引报告第 14 页：开放权重模型占总 Token 量 66% 但仅占支出 27%，闭源权重占 34% 却占支出 73%；文章自行折算“单位 Token 支出强度”约 5.3 倍并注明不能当同质量模型官方单价倍数；榜单含多款标“free”的模型，报告脚注只代表 Vercel 一个网关。
  confidence: medium
  scope: 单一网关（Vercel AI Gateway）2026-11 活动数据，混合模型档位、任务类型与免费额度
  relation: new
  targets: []
  note: ''
- key: c5
  kind: practice
  statement: 企业评估 AI 项目应做六项尽调检查：预算来源、上线前基线与真实成本、全口径单位经济模型、Outer Loop 的可回滚与可审计、数据与评测资产及后训练权重的归属与可迁移性、收入合同反映的是试点热情还是长期依赖。
  evidence: 文章第八节列出六个检查问题，并附报告 PDF 链接；作者同时给出对企业决策的具体建议：先挑结果可验证、预算可归因、风险可控制的业务流程，把它从演示一路干到生产。
  confidence: medium
  scope: 企业 AI 项目尽调与立项评审；作者归纳的清单
  relation: new
  targets: []
  note: ''
claim_effects:
- key: c1
  relation: new
  claim_id: C-014
  targets: []
- key: c2
  relation: supports
  claim_id: null
  targets:
  - C-003
  - C-006
- key: c3
  relation: new
  claim_id: C-015
  targets: []
- key: c4
  relation: new
  claim_id: C-016
  targets: []
- key: c5
  relation: new
  claim_id: C-017
  targets: []
open_questions:
- 报告为投资机构年度展望，多个数字来自上市公司财报会自述口径，需独立审计或后续数据验证。
- 按结果计费与混合计费在企业采购中的实际签约比例尚缺公开数据。
---

## 文章速览

- **研究问题 / 背景**：Battery Ventures 发布 48 页《The State of AI 2026》（数据主要截至 2026-12-14），玄姐把它拆成对企业的 7 个判断与 6 个尽调问题。
- **方法与材料**：作者逐页解读报告，引用报告图表、上市公司财报电话会口径与 Vercel 网关数据；部分结论附加了作者自己的适用边界和简化算例。

## 核心观点与论证

1. **预算口径迁移**：AI 靠 Token 试图打开的是知识工作预算而非软件预算，客户对标从 License 变成内部人力、外包与咨询费。但文章引用报告第 26 页风险清单提醒：除编码和客服外 ROI 尚未充分证明，40 万亿美元只是方向。
2. **算力进入“借钱建厂”阶段**：三大云 12 个月资本开支约 5,260 亿美元，剩余履约义务积压约 1.816 万亿美元（约 3.5 倍）；三家云厂商资本开支占经营现金流 2026/2027/2028 为 104%/113%/102%，自由现金流为负。企业需要异构路由：任务难度路由、预算上限、主备两条推理链路、盯承诺消费条款。
3. **开放权重改写成本曲线**：开放模型 Token 量占 66%、支出占 27%；报告给出 Route → Post-train → Optimize 三步，以及“先把 Evals 做扎实，再谈自进化”。
4. **两道鸿沟**：传统 SaaS 一道 PMF 鸿沟，AI 原生公司还有商业可行性鸿沟，基础模型让 PMF 更快但毛利被推理与交付成本压到 ~20%，单位经济优化后到 60%+ 才适合规模扩张。
5. **SaaS 护城河换位**：从记录系统（System of Record）到智能与行动层（Intelligence and Action Layer），四条打法逐条反过来；但作者补充：行动层负责把活干成，记录层继续保证账不能错，共存的窗口比“颠覆者叙事”更长。
6. **编码是先行指标**：编码与客服先跑到“AI 自主行动”，因为任务数字化、结果可验证、环境可隔离、价值可计量；但新瓶颈是 Outer Loop（评审、测试、CI/CD、生产工程、安全）。
7. **FDE 走到交易中央**：销售与交付组织从卖许可证转向与 FDE 一起做 POC、跑通第一个负载、建立价值指标；计费从按席位转向按消耗/按价值，作者更看好早期的混合计费。

## 关键结论、数据与事实

- 三阶段毛利演化（报告第 16 页口径）：建产能阶段芯片毛利可达约 75%、应用层实验产品毛利为负；建产品阶段应用毛利率约 20%，云与推理服务商 30%–60%；Agent 干活阶段按结果收费的应用毛利率有机会回到 60%+。
- 上市公司口径举例（报告第 6 页）：ServiceNow 内部 AI 年化价值超 10 亿美元；DoorDash 接近 2/3 代码由 AI 编写；Wells Fargo 工程团队效率提升 30%–35%；Klarna AI 助手承担约 853 名全职员工工作、节省约 6,000 万美元；Santander 披露 1.94 亿欧元业务价值。作者提醒这些数据口径不完全一致。
- AI 原生公司达到 10 亿美元年化收入的用时约为上一代互联网/云计算领军公司的 1/3，员工人数约 1/5。
- 中间层数字：开放权重模型 66% Token 量 vs 27% 支出；4 个开放权重模型后训练后全通过率 20.8%–30.3%，超过某闭源对比模型 27.1%（特定任务评测，不可外推）。
- 作者自算示意：100 元收费中模型 12 元、重试评测 5 元、人工兜底 18 元、FDE 25 元，单均成本 60 元，毛利率 40%。

## 对团队 / 业务的启示

- 做企业 AI 立项前，先按六个检查问题核对预算来源、基线、全口径单位经济、Outer Loop 治理、数据归属与合同形态。
- 评估 Agent 方案时把重点从“演示是否惊艳”转向异常路径：能否停下、退回、审计、说清谁批准了哪一步。
- 自有模型建设应按“上下文与 Harness → 评测集与追踪数据 → 高频稳定可验证任务的后训练”排序，不要一上来预训练基础模型。
- 逻辑推理、工程落地前提：需要可计量的基线数据与稳定评测集；不适用于结果难以验证、责任模糊的流程。

## 局限、争议与待验证

- 报告来自投资机构，天然带有行业展望的乐观倾向；多个数据为上市公司管理层自述，不是统一审计口径。
- 文章对报告部分预测（如 2027 年模型与能力阶段）提醒为“示意或预期”，不应引用为已发布事实。
- 作者自己的混合计费建议属于经验判断，缺公开签约数据。
- 文末含该账户常规的 AITutor 课程引流与扫码信息；主体为报告解读，非广告软文（引流部分未纳入分析证据）。

## 关联阅读

- 本专题 C-003（分层评测体系）、C-006（知识飞轮）与本文“先做 Evals 再谈自进化”“先做上下文与 Harness”的路径相关。
- 报告原文 PDF：https://www.battery.com/wp-content/uploads/2026/12/Battery-2026-The-State-of-AI.pdf
