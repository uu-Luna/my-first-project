# 第九轮检查点：SQL分析层与来源质量审计增强

日期：2026-12-17
基于：第八轮项目包（175条观察）

## 本轮重新审查发现

原 `sql/analytics.sql` 的指标覆盖查询直接对 `v_observations_clean` 按省统计指标数，没有区分 `comparison_eligible` 与C级地方专题观察。该查询虽然可描述“已收录指标数量”，但若使用“覆盖”或“可比指标”措辞，容易造成误读。

## 本轮修改

1. 新增SQLite视图 `v_metric_coverage_2024`，分别输出：
   - `n_observed_metrics`：该省2024年所有已收录指标数；
   - `n_comparable_metrics`：逐条符合A/B且允许比较的指标数；
   - `n_local_or_excluded_metrics`：C级或明确排除的指标数；
   - `n_observations`：观察记录数。
2. 新增 `v_source_quality_2024`，按地区、来源ID、来源标题、来源等级和核验状态汇总观察数、可比较数及排除数。
3. 修改 `sql/analytics.sql`，把原覆盖查询改为同时展示可比和非可比数量，并补充来源质量与C级排除明细查询。
4. `scripts/run_pipeline.py` 增加SQL视图导出，生成 `sql_metric_coverage_2024.csv` 和 `sql_source_quality_2024.csv`。
5. 增加测试：确保31省覆盖矩阵完整、河北3项观察计入已收录数但可比较数为0，且可比较指标数不会超过观察指标数。

## 实际运行结果

- 原始观察：175条；2024年观察161条；2024年有观察的省份17个。
- 2024年主比较面板：31行，其中城镇新增就业有A/B可比数据的省份16个。
- 河北：3项观察均保留，但 `n_comparable_metrics=0`、`n_local_or_excluded_metrics=3`。
- SQLite视图：6个。
- HTML图表：8张重新生成。
- 数据质量：0 errors、0 warnings。
- 自动化测试：15/15通过。

## 研究边界

河北数据目前来自政府新闻网站刊载的统计公报全文，数值可与另一政府新闻网站转载文本交叉核对；但尚未追溯到河北省统计局主站原始入口，且尚未与人社事业统计口径完成逐项等价审核，因此继续保留C级、不进入跨省比较。不得把本轮SQL增强描述成新增省份正式可比数据。
