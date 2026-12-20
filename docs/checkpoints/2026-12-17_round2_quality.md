# 检查点：2026-12-17 第二轮质量体系升级

## 本阶段完成

- 修复 README/前期资料检查/全国报告/广东档案中过时的一致性描述；
- 建立 `docs/document_consistency_audit.md`、`docs/research_quality_audit.md`；
- 指标字典从 5 字段扩展到 18 个研究字段，53 个指标；
- 新增 `job_to_seeker_ratio`、`registered_unemployment_rate`、`public_market_job_seekers` 等未覆盖指标定义；
- 132 条正式观察新增来源定位、提取方式、换算说明、核验状态、A/B/C 逐条比较资格；
- 逐条比较结果：A 58、B 14、C 60；72 条原 eligible 全部 A/B；
- 新增 `observation_comparability_audit.csv`、15 项测试、新文档；
- 更新 SQLite schema/view（新增字段），保留原 132 条原始值。

## 新增/修改文件

- `data/reference/metric_dictionary.csv`
- `data/raw/official_observations.csv`
- `data/processed/observation_comparability_audit.csv`
- `sql/schema.sql`、`sql/transformations.sql`
- `src/china_employment/validate.py`、`ingest.py`
- `scripts/upgrade_metric_dictionary.py`、`scripts/enrich_observations.py`
- `docs/document_consistency_audit.md`、`docs/research_quality_audit.md`、
  `docs/metric_dictionary_methodology.md`、`docs/province_research_method.md`、
  `docs/historical_data_progress.md`、`docs/research_questions_and_findings.md`
- `tests/test_pipeline.py`

## 关键发现

- 12 省、132 条、15 来源、53 字典指标、72 条比较记录已统一。
- 浙江 2024 人社公报 22 项、黑龙江 2024 人社公报 8 项已进入正式层。
- 调查失业率、登记失业率、求人倍率、见习岗位/人数/人次、调解仲裁合计等指标边界已在字典和审计文档中明确。

## 尚未解决

- 19 省尚无正式数据（吉林有前期线索）；
- 南京 66 行仍待官方原文核验；
- 浙江 2023 原链接 404、2025 待核验；
- 广东 9 项已见原文服务供给指标待入库；
- 2020—2023/2025 省级历史面板尚未建立。

## 运行状态

- `python scripts/run_pipeline.py` 可运行；
- 15 项测试通过；
