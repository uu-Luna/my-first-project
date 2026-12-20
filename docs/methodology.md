# 方法说明

## 数据获取

1. 检索官方省级国民经济和社会发展统计公报、人社事业发展统计公报、政府开放平台；
2. 打开原文，人工摘录数值与上下文；
3. 广东人社公报使用官方 PDF 原文下载并提取（保留 `data/raw/downloads/gd.pdf` 与 `gd.txt`）；
4. 只使用能追溯到官方发布原文的观察；地方门户未取得原文的省份不录入。

## 处理流程

```text
data/raw/official_observations.csv
        ↓ 校验（字段/省份范围/年份/来源等级/重复/数值范围）
data/staging/observations_clean.csv
        ↓ SQLite schema + SQL views（v_panel_2024 / v_standardized_2024 / v_missingness_2024）
data/processed/*.csv + china_employment.sqlite
        ↓ Plotly
outputs/charts/html/*.html + reports/*.md
```

## 比较与统计方法

- 2024 面板：只有 `comparison_eligible=true` 的记录进入宽表；缺失省份为 NaN，不填 0。
- 相关分析：两两可用样本的 Spearman 秩相关，明确记录 pairwise_n；样本量很小（多数 5–8 省），只能作探索性线索，不能当因果结论。
- 数据公开程度：按 10 个目标指标在本轮检索中是否取得官方同口径数据构造“核验覆盖度代理”，不是官方治理绩效评价。
- 地图：31 省边界中，有数据的省份按数值着色，缺失省份用浅灰色单独图例，不显示为 0。

## 局限

1. 31 省中只核验到 15 省，不能做真正的全国排名或全国平均；
2. 缺乏 2020—2023 年逐省同定义面板，历史趋势仅补充全国口径；
3. 人社统计公报为年度汇总，无法分析季度和人群结构；
4. 跨地区执法/公开习惯会影响案件数和追发金额，不能把执法结果直接当作权益水平；
5. 人口分母只取得部分省份，且 16-59 岁人口仅山东有完整同页数据。
