# 测试夹具：公众号清单

> 仅供 `tests/test_pipeline.py` 在临时目录中使用，与生产 `accounts.md` 无关；请勿据此调整真实跟踪名单。
>
> 本文件是公众号注册表的**唯一来源**（Single Source of Truth）。每个 `slug` 对应一个 `accounts/<slug>/` 归档目录，不要手工创建目录或改动 `slug`。
>
> - 新增账号：`python scripts/repo.py add-account --slug <slug> --name "<名称>" --focus "<跟踪重点>" --cadence weekly`，或手动在下方表格追加一行。
> - 状态仅支持 `active`、`paused`、`archived`；只有 `active` 账号可以入库新文章。
> - 单元格内不要出现 `|` 或换行；暂缺信息填 `待核实`，无内容填 `—`。
> - 首批条目是选号建议，不代表官方认证信息；`微信号` 请按实际关注结果补全。

<!-- ACCOUNTS:START -->
| slug | 公众号 | 微信号 | 状态 | 跟踪重点 | 建议频率 | 备注 |
| --- | --- | --- | --- | --- | --- | --- |
| jiqizhixin | 机器之心 | 待核实 | active | 大模型前沿、AI 研究进展、产业动态 | weekly | 首批建议清单，按需调整 |
| qbitai | 量子位 | 待核实 | active | AI 前沿进展、模型与产品、产业观察 | weekly | 首批建议清单，按需调整 |
| infoq | InfoQ | 待核实 | active | 软件架构、工程实践、AI 工程化与研发效能 | weekly | 首批建议清单，按需调整 |
| alitech | 阿里技术 | 待核实 | active | 大模型与云原生工程实践、业务落地案例 | weekly | 首批建议清单，按需调整 |
| tencenttech | 腾讯技术工程 | 待核实 | active | 后台架构、AI 工程化、研发效能与工程文化 | weekly | 首批建议清单，按需调整 |
| bytedancetech | 字节跳动技术团队 | 待核实 | active | 基础架构、算法工程、AI 应用与工程实践 | weekly | 首批建议清单，按需调整 |
| meituantech | 美团技术团队 | 待核实 | active | 工程架构、算法、研发效能与 AI 实践 | weekly | 首批建议清单，按需调整 |
<!-- ACCOUNTS:END -->
