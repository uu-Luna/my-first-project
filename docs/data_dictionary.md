# 数据字典

## 原始观察表 `data/raw/official_observations.csv`

| 字段 | 说明 |
|---|---|
| region | 省级行政区简称 |
| year | 报告年度（本项目原始正式观察为 2024） |
| metric_code | 标准化指标代码 |
| raw_value / raw_unit | 官方原文数值与单位 |
| standard_value / standard_unit | 转换后的标准数值与单位 |
| source_id | 来源编号 |
| source_title / source_url / source_tier | 原始来源、网址、可信度等级（全为二级官方公报） |
| publisher / publish_date / retrieved_date | 发布机构、发布日期、获取日期 |
| evidence_quote | 原文摘录，用于人工复核 |
| comparison_eligible | 是否允许进入跨省正式比较 |
| notes | 口径备注 |

## 指标字典 `data/reference/metric_dictionary.csv`

包含 53 个候选指标。重点区分：
- **可比较**：`new_urban_employment`、`reemployed_unemployed`、`difficult_persons_employment`、`urban_survey_unemployment_rate`、`subsidized_vocational_training`、`mediation_success_rate`、`arbitration_case_closure_rate` 等。
- **不可比较/仅地方专题**：`labor_dispute_cases_total`（调解+仲裁合计口径不一）、`public_employment_service_orgs`（机构 vs 窗口）、`youth_internship_posts` / `youth_internship_participants` / `youth_internship_visits`（岗位、人数、人次不可混比）、`recovered_wages` 中安徽为欠薪案件窄口径等。

## 参考表

- `data/reference/provinces.csv`：31 个大陆省级行政区及 adcode。
- `data/reference/population_2024.csv`：已核验的年末常住人口；仅山东有同页公开的 16-59 岁占比，其他省份 16-59 岁分母缺失，不估算。
- `data/raw/national_trend.csv`：2021—2024 全国城镇新增就业，2021/2023 为从相邻年度公报“比上年增减”反推，并标注推导。
- `data/reference/china_provinces.json`：地图边界（阿里云 DataV 公开 GeoJSON），仅作可视化底图。

## 标准单位

- 就业人数：万人
- 比率：%
- 培训：万人次
- 案件：万件
- 金额：亿元
- 公共服务机构：家/个（仅地方比较，不混用）
