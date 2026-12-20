# 指标字典方法论

## 字段设计

`data/reference/metric_dictionary.csv` 至少包含 16 个研究字段：

- `metric_code`：稳定的内部指标代码，不随省份原文名称变化；
- `metric_name`：标准化中文名；
- `original_metric_names`：各省官方文件可能使用的名称；
- `definition`：官方定义或明确标记“待核验”；
- `statistical_object`：统计对象；
- `statistical_scope`：统计范围；
- `statistical_period`：统计周期；
- `standard_unit` / `raw_unit`：标准单位与原始单位；
- `conversion_rule`：单位转换规则；
- `numerator` / `denominator`：率/倍率类指标的分子分母；
- `data_source_type`：适用的来源类型；
- `comparability_level`：A/B/C 比较资格；
- `exclusion_conditions`：排除条件；
- `known_limitations`：已知限制。

## 比较资格

- **A 级**：定义、对象、范围、单位、周期一致，且来源为官方二级来源；可以进入“已核验省份子集”的共同比较，但当覆盖不足 31 省时不得称全国排名。
- **B 级**：定义总体可比，但覆盖或个别省份口径有限；只能做有限比较，需剔除不合格记录。
- **C 级**：地方特色指标或口径不可比；只进入地方专题，不参与全国排名/汇总。

## 明确边界

- 城镇调查失业率 ≠ 城镇登记失业率；
- 劳动争议“调解+仲裁合计” ≠ 仲裁单列 ≠ 调解单列；
- 见习岗位数 ≠ 见习人数 ≠ 见习人次；
- 欠薪线索 ≠ 确认欠薪案件；
- 追发工资金额 ≠ 欠薪总额；
- 公共就业服务市场供求是重点调查，不代表全社会；
- 招聘岗位次数 ≠ 实际岗位数 ≠ 入职人数；
- 培训人次 ≠ 培训人数；
- 毕业生登记未就业口径 ≠ 全体高校毕业生。

## 编码规则

- 原始值、原始单位永远保留在 `official_observations.csv`；
- 换算后的值写入 `standard_value`，过程写入 `conversion_note`；
- 不把不同单位、不同对象、不同周期的数据合并到同一个指标代码；
- 无法确认官方定义时写“待核验”，不补写想象定义；
- 任何新的指标必须先在字典登记，再进入原始数据表。

## 更新顺序

```text
scripts/build_curated_sources.py
  -> scripts/upgrade_metric_dictionary.py
  -> scripts/enrich_observations.py
  -> scripts/run_pipeline.py
  -> unittest
```

这样可确保原始值、字典和证据字段一起更新。
