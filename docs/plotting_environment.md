# 绘图、报告与运行环境说明

## 1. 实际测试环境记录

本项目的不同脚本使用了不同 Python 环境。下面只记录本次实际核对过的版本；解释器安装路径不写入项目。

| 用途 | Python | 组件版本 | 记录结果 |
|---|---|---|---|
| 静态图（pandas + matplotlib） | 3.14.3 | pandas 3.1.2、matplotlib 3.11.2、numpy 2.5.5 | `plot_matplotlib_charts.py` 实际运行成功 |
| 数据管道 / Plotly 交互图 | 3.14.3 | pandas 3.1.0rc0、numpy 2.5.4、plotly 7.1.0 | `run_pipeline.py`（Plotly）实际运行成功 |
| DOCX 报告 | 3.12.14 | pandas 3.0.1、numpy 2.3.5、python-docx 1.2.0 | `build_final_report.py` 实际生成 DOCX |
| 来源 PDF 提取（历史环节） | — | pypdf 7.4.0 | 用于历史官方 PDF 文本提取；不是最终运行流水线的必需步骤 |

上述版本分别来自实际使用的组件环境，不代表同一个解释器中一次性完整安装过这些全部组合。`requirements.txt` 保留最低依赖要求；本次各组件实际版本见 `docs/component_versions.md`（该文件是组件版本参考，不是完整统一环境锁定文件）。

## 2. Python 依赖

`requirements.txt` 负责 Python 包：

```bash
pip install -r requirements.txt
```

包含 pandas、numpy、plotly、pypdf、matplotlib、python-docx。`pip install -r requirements.txt` **只安装 Python 依赖，不会安装 LibreOffice Kit**。

静态图生成：

```bash
python scripts/plot_matplotlib_charts.py
```

脚本会打印实际 Python/pandas/matplotlib 版本；它使用 `MPLCONFIGDIR` 指向项目内 `.mplconfig` 并强制使用无显示后端 `Agg`，避免字体缓存权限问题。

## 3. LibreOffice Kit 与 PDF 导出

- `scripts/build_final_report.py` **只负责生成 `reports/final_report.docx`**；
- `reports/final_report.pdf` 通过外部 **LibreOffice Kit** 将 DOCX 导出，项目仓库不包含 LibreOffice Kit 二进制；
- LibreOffice Kit 不属于 Python `requirements.txt`，需要用户单独安装或配置；
- 如果未安装/未配置 LibreOffice Kit，Python 数据处理、SQLite、Matplotlib 静态图、Plotly 交互图和 HTML 看板仍可运行，DOCX 也可生成，但不能由当前流程自动导出 PDF；
- 本仓库不提供固定的本机安装路径或自动调用脚本；请使用你环境中已配置的 LibreOffice Kit 导出 PDF。

## 4. 图表与报告分工

- `scripts/plot_matplotlib_charts.py`：生成 PNG/SVG 静态统计图；
- `src/china_employment/visualize.py`：生成 Plotly 交互 HTML；
- `scripts/build_dashboard.py`：生成统一 HTML 看板；
- `scripts/build_final_report.py`：生成正式 DOCX 报告；
- `scripts/correlation_audit.py`：复算 Spearman 并输出样本；
- `scripts/run_pipeline.py`：执行数据校验、SQLite、指标审计和 Plotly 图。

## 5. 推荐复现顺序

1. 创建并激活 Python 环境；
2. `pip install -r requirements.txt`；
3. `python scripts/run_pipeline.py`；
4. `python scripts/plot_matplotlib_charts.py`；
5. `python scripts/build_dashboard.py`；
6. `python scripts/build_final_report.py`（生成 DOCX）；
7. `python -m unittest discover -s tests -v`；
8. 如果需要 PDF，再使用已配置的 LibreOffice Kit 把 `reports/final_report.docx` 导出为 `reports/final_report.pdf`。

## 6. 说明

项目不包含个人账号、API Key、Token、密码或本机配置文件。原始数据构建后的正式 CSV、SQLite 和已生成图表可以直接使用；重新运行数据流水线需要完整的 `requirements.txt` 依赖。
