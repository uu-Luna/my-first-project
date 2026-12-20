# 检查点：2026-12-17 项目基线审计

## 本阶段完成

- 实际审查项目文件、CSV、SQLite、SQL、Python、HTML 图表、报告、测试。
- 发现原项目只有 10 省 105 条 2024 年观察；21 省缺失，不能冒充全国 31 省。
- 建立 141 行前期研究交接清单、31 省覆盖矩阵、31 个省独立研究档案。
- 建立项目现状审计、交接文档、进度文件和检查点制度。

## 新增/修改文件

- `docs/project_status_audit.md`
- `docs/previous_research_handover.md`
- `docs/project_progress.md`
- `docs/checkpoints/2026-12-17_baseline_audit.md`
- `data/reference/previous_research_inventory.csv`
- `reports/province_research_coverage.csv`
- `data/province_research/<31省>/research_notes.md`
- `scripts/build_previous_research_inventory.py`
- `scripts/build_province_research_files.py`

## 数据来源

- 前期会话数字已逐条进入交接清单；未核验标注待核验。
- 正式层来源仍为已打开官方公报纸质/网页/PDF。

## 关键发现与口径判断

- 南京是地级市，不能当江苏全省数据。
- 广东争议 95.96 万件为调解+仲裁合计，不能与单独仲裁案件比较。
- 青年见习岗位、人数、人次分开。
- 数据公开程度只是本项目检索覆盖代理。

## 尚未解决 / 下一阶段

- 19 省尚无正式层数据。
- 南京 2021—2025 共 66 行待核验。
- 浙江 2023/2025 待核验。
- 下一步：第一批补齐吉林/福建/河北/河南/湖南等。
