# Spearman 相关性复算说明

## 使用的指标

- x：`subsidized_vocational_training`（补贴性职业技能培训，万人次）
- y：`new_urban_employment`（城镇新增就业，万人）

## 样本与筛选规则

- 年份：2024 年；
- 数据等级：只用 `comparability_level` 为 A/B 的记录；
- 地区：同时具有两个指标 A/B 记录的省份；
- 缺失处理：按省份配对后做 pairwise complete cases，不插值、不补 0；
- 计算方法：对 x、y 分别做平均秩，再计算 Pearson 相关系数（等价于 Spearman 秩相关）。

## 当前复算结果

- 样本量：**n=10**；
- 样本省份：**上海、吉林、四川、安徽、山东、广东、江苏、湖北、辽宁、黑龙江**；
- Spearman ρ = **0.406**（脚本输出的精确值为 0.406060606...）；
- 计算脚本：`scripts/correlation_audit.py`
- 复算输出：
  - `data/processed/correlation_training_new_employment.json`
  - `data/processed/correlation_training_new_employment_sample.csv`

## 解释边界

这是小样本探索性相关。培训供给和新增就业同时受经济规模、产业结构、统计制度、政策发布口径影响，不能解释为“培训促进/没有促进就业”，也不能用于预测。结果只作为数据探索线索。

## 复现

```bash
python scripts/correlation_audit.py
```

代码不写死相关系数；每次从 `official_observations.csv` 读取当前正式数据层重新计算。
