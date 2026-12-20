# 文档一致性审计

> **本文件为项目历史审计快照，记录的是当时的项目状态。当前项目状态以2026-12-20最终验收记录和最新正式数据层为准。本文件中的统计数量不代表当前项目状态。**


审计日期：2026-12-17
审计对象：README、project_progress、project_status_audit、previous_research_handover、national/regional analysis、source catalog、coverage matrix、metric dictionary、SQLite、CSV。

## 1. 权威口径（当前）

| 项目 | 当前权威值 |
|---|---:|
| 研究范围 | 31 个大陆省级行政区 |
| 已核验正式数据省份 | 15 |
| 正式观察 | 158 条 |
| 指标字典 | 53 个 |
| 正式观察实际出现指标 | 48 个 |
| 正式来源 | 18 个 |
| 跨省比较记录 | 83 条 |
| A 级 | 67 条 |
| B 级 | 16 条 |
| C 级 | 64 条 |
| 前期研究交接清单 | 141 行 |
| 测试 | 15 项通过 |

## 2. 已发现并修复的不一致

| 问题 | 位置 | 修复 |
|---|---|---|
| README 底部仍写“尚未获得浙江人社公报” | README.md | 改为浙江 2024 人社公报已核验；南京与浙江 2023/2025 仍待核验 |
| 前期资料检查仍说浙江只使用统计公报 3 项 | docs/prior_research_review.md | 改为浙江 2024 人社公报 22 项已核验 |
| 全国报告中的 15 省名单漏天津、黑龙江 | reports/national_analysis.md | 补入天津、黑龙江 |
| 广东档案可能被误解为人社公报与统计公报混用 | data/province_research/广东/research_notes.md | 明确只使用人社公报，未使用统计公报/城市数据 |
| 项目审计中省份/来源/指标数仍用旧值 | docs/project_status_audit.md | 改为 15 省、19 来源、158 条、53 对照指标、83 条比较资格 |
| 报告/README 中 50/105/10 省/21 省等旧数字 | 多个文档 | 统一为 53/132/12/19 |
| 培训-新增就业相关结果旧为 -0.14,n=8 | README/全国报告 | 更新为 0.406,n=10；方向描述修正为弱正相关 |
| 项目测试数量旧为 11 | 多个文档 | 更新为 15 |

## 3. 交叉校验

- `data/raw/official_observations.csv`：158 行、15 省、19 个 source_id、83 条 comparison_eligible=true、A/B/C = 69/16/73。
- SQLite `observations`：158 行；`v_panel_2024`：31 行；`v_observations_clean` 可读取新证据字段。
- `README`：16 / 31、158 条、53 个指标、16 个缺失。
- `reports/national_analysis.md`：已包括天津、黑龙江，标准化结果浙江 118.33→177.41。
- `data/reference/metric_dictionary.csv`：53 行、18 列，包含新增研究字段。
- `data/reference/previous_research_inventory.csv`：141 行。
- `reports/province_research_coverage.csv`：31 行。

## 4. 仍需警惕的一致性风险

1. 图表 HTML 仍是旧图，标题/数值由 2024 数据现算，但旧图在新增天津/黑龙江后需重新生成确认（pipeline 已重新生成）。
2. 数据公开程度代理中 21→19 的旧文本需在未来每次更新时同步替换。
3. 南京/浙江 2023/2025 一旦补入，必须同步更新“16 省/158 条/19 来源”以及全部报告和测试中的数字。
4. `official_observations.csv` 新增字段后，任何直接读取旧列位置的脚本都需要检查。
5. 2026-12-17 之后的每批数据必须运行 `python scripts/run_pipeline.py` 和 `unittest`，并更新本审计。


## 5. 2026-12-17 本次复核后的权威快照

从当前 `official_observations.csv` 与重跑管道结果重新计算：16 个省份、158 条观察、19 个来源、60 个字典指标（48 个实际出现）、A/B/C = 69/16/73，`comparison_eligible=true` 为 83 条。人口分母可用省份为 8 个；16—59 岁分母为山东、湖南。培训与新增就业 Spearman ρ=0.406，pairwise n=10。

本次已修正全国报告和当前状态文档中仍残留的 12 省、19 省缺失、72 条 eligible、7 省人口分母及 n=9 等旧值。历史检查点中的旧数字保留为历史记录，不代表当前状态。