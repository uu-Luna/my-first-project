# 最终独立验收记录（2026-12-20 修订版）

验收对象：`china-employment-analytics/`（由用户提供的 round13 ZIP 解压，并完成文档、绘图和交付收尾）。

## 一、验收结论

项目已达到可展示作品集完成度；同时必须保留以下边界：

> 研究框架为 31 省，但 2024 年只有 21 省取得官方观察，19 省进入城镇新增就业 A/B 主比较；不是 31 省完整面板，也不是全国排名。

## 二、验收表

| 检查项目 | 检查结果 | 证据文件/位置 | 是否修复/处置 |
|---|---|---|---|
| 数据文件完整性 | 通过 | `data/raw/official_observations.csv`：204 条记录；`data/processed/` 派生表齐全 | 保留 |
| 核验状态拆分 | 通过 | 204 条记录：已核验 202 条、待二次核验 2 条；2024 年 190 条 | 本轮修正表述 |
| 2024 年覆盖 | 通过 | 2024 年有官方观察 21 省；新增就业 A 级 19 省、C 级 2 省（河北、新疆）；A/B 主比较 19 省 | 核对 |
| 城镇调查失业率 | 通过 | 2024 年 7 省：北京 4.1、上海 4.2、浙江 4.5、湖北 5.3、四川 5.3、重庆 5.3、云南 5.0（%） | 本轮修正 |
| 数据库完整性 | 通过 | `data/processed/china_employment.sqlite`：observations 204 行，8 个视图；SQLite 可打开 | 保留 |
| SQL执行情况 | 通过 | `sql/schema.sql`、`transformations.sql`、`analytics.sql`；视图重建成功 | 保留 |
| Python运行情况 | 通过 | `python scripts/run_pipeline.py` 成功；`scripts/plot_matplotlib_charts.py` 使用用户 Python 3.14 + pandas/matplotlib 运行成功 | 本轮重新运行 |
| 图表完整性 | 通过 | `outputs/charts/png/` 11 张 PNG；`outputs/charts/svg/` 6 张 SVG；`outputs/charts/html/` 8 张交互 HTML；看板 `outputs/dashboard/index.html` | 本轮重新生成 |
| 报告与数据一致性 | 通过 | README/全国报告/地方报告/看板/验收记录统一为：204/202/2、21/19、A/B/C=79/16/109、ρ=0.406,n=10 | 本轮修复 |
| 来源与口径质量 | 通过（有边界） | 实际引用 28 个 source_id；来源目录 36 条；每条观察保留来源 URL、原文摘录、来源页/位置、A/B/C 理由 | 保留 |
| 自动化测试 | 通过 | `python -m unittest discover -s tests -v`：20/20 通过 | 保留/新增交付物测试 |
| 图表数据正确性 | 通过（限定样本） | 19 省新增就业、8 省标准化、10 省培训-新增就业相关（ρ=0.406,n=10）、7 省调查失业率等均由正式 CSV 重新计算 | 本轮重新生成 |
| 看板筛选 | 通过 | `outputs/dashboard/index.html`：省份/年份/指标/比较级别筛选 204 条观察明细；JS 语法检查通过 | 本轮修复 |
| PDF报告 | 通过 | `reports/final_report.docx`、`reports/final_report.pdf`（10 页，`%PDF-`） | 本轮重新生成 |
| 原始证据抽查 | 通过（23条） | `data/processed/evidence_spot_check.csv`；`docs/evidence_spot_check.md` | 保留 |
| 历史连续性 | 未完成 | `data/processed/cross_year_continuity_audit.csv`：2023/2025 仅浙江少量观察，`trend_use_approved` 全为 false | 保留限制，不拼接 |
| 旧审计快照标注 | 通过 | `project_status_audit.md`、`research_quality_audit.md`、`document_consistency_audit.md` 顶部已加历史快照说明 | 本轮修复 |

## 三、当前正式数据状态（唯一口径）

- 数据集收录观察记录：**204 条**
- 已核验观察记录：**202 条**
- 待二次核验观察记录：**2 条**
- 年份：2024 年 **190 条**；2023 年 **12 条**；2025 年 **2 条**
- 2024 年有官方观察省份：**21 / 31**
- 2024 年城镇新增就业观察：**21 省**
  - A 级：**19 省**，进入 A/B 主比较
  - C 级：**2 省**（河北、新疆），仅地方专题
- A/B/C 比较资格：**79 / 16 / 109**；A/B 合计 95 条
- 来源目录：**36 条**；观察层实际引用：**28 个**
- 指标字典：**60 项**；正式观察实际出现：**55 项**
- 测试：**20 项通过**

A/B/C 是“比较资格”，已核验/待二次核验是“证据核验状态”，两者不是同一维度；C 级不等同于未核验，待核验也不自动等于 C 级。

## 四、2024 年核心指标覆盖

| 指标 | 2024 全部观察省份 | A/B 省份 | 说明 |
|---|---:|---:|---|
| 城镇新增就业 | 21 | 19 | 河北、新疆 C 级 |
| 失业人员再就业 | 16 | 14 | 2 条 C 级 |
| 就业困难人员就业 | 14 | 12 | 2 条 C 级 |
| 城镇调查失业率 | 7 | 7 | 7 省均有 A 级记录 |
| 补贴性职业技能培训 | 11 | 10 | 1 条 C 级 |
| 调解成功率 | 9 | 8 | 1 条 C 级 |
| 仲裁结案率 | 10 | 9 | 1 条 C 级 |
| 追发工资等待遇金额 | 10 | 8 | B 级有限比较 |
| 劳动保障监察案件 | 7 | 5 | B 级有限比较 |

## 五、19省 vs 18省核查

实际重新统计（`data/raw/official_observations.csv` + `observation_comparability_audit.csv`）：

- 2024 年城镇新增就业总观察：**21 个省份、21 条记录**；
- A 级 **19 条**、C 级 **2 条**（河北、新疆）；
- **A/B 主比较面板 = 19 个省份**，不是 18 个；
- 其余 10 省无 2024 新增就业正式观察，地图为缺失灰色；
- `reports/national_analysis.md` 的 19 省主比较表与数据核对一致。

## 六、Spearman 相关性复算

- 指标：补贴性职业技能培训（万人次） × 城镇新增就业（万人）；
- 筛选：2024 年、A/B 级、两指标同时非缺失；
- 缺失处理：pairwise complete cases，不插值、不补 0；
- 结果：**n=10，ρ=0.406**（脚本复算值 0.4060606...）；
- 样本省份：上海、吉林、四川、安徽、山东、广东、江苏、湖北、辽宁、黑龙江；
- 代码：`scripts/correlation_audit.py`；输出：
  - `data/processed/correlation_training_new_employment.json`
  - `data/processed/correlation_training_new_employment_sample.csv`
- 说明：`docs/correlation_method.md`；小样本探索性相关，不能解释因果关系。

## 七、本轮修复/补齐

1. 修复城镇调查失业率数量错误：7 省（补充重庆 5.3%、云南 5.0%），并同步 README、全国报告、看板、DOCX/PDF。
2. 统一观察状态表述：数据集收录 204 条、已核验 202 条、待二次核验 2 条；不再把 204 条统称为“已全部核验”。
3. 三份旧审计文档顶部加历史快照说明；README 增加新会话阅读顺序。
4. 使用 pandas + matplotlib（用户 Python 3.14）重新生成主要静态图表：11 PNG、6 SVG；保留 8 张 Plotly 交互 HTML。
5. 更新 `outputs/dashboard/index.html`、`reports/final_report.docx`、`reports/final_report.pdf`。
6. 新增 Spearman 复算脚本、样本文件和说明文档。
7. 更新最终 ZIP 并验证解压完整性。

## 八、仍然存在的重大限制

- 31 省中仅 21 省有 2024 年官方观察；10 省（如广西、江西、甘肃、内蒙古等）尚未取得符合标准的人社年度公报原文，未补造。
- 2023—2024 连续面板未建立；浙江 2023 年 12 条和 2025 年 2 条观察未通过连续性审计。
- 公共就业服务市场供求、行业/职业岗位需求、青年求职需求等 31 省同口径面板不完整。
- 新疆部分核心就业指标含兵团；河北部分指标待口径复核；均不进入 A/B 主比较。
- 相关性分析 n=10，仅探索性，不能预测或因果推断。
- 数据公开程度代理不代表治理水平。

## 九、结论

项目达到可展示作品集完成度：可打开统一看板，查看 matplotlib PNG/SVG 与 Plotly HTML，阅读 10 页 PDF 报告，检查 Python/SQL/SQLite 源码并按 README 复现主要流程。但它是“21 省 2024 官方观察、19 省主比较”的有限样本项目，不是 31 省完整面板或全国排名。
