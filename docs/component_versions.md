# 组件版本参考（非统一环境锁定）

本文件记录本次实际验证过程中使用过的组件版本，用于帮助排查环境差异。**它不是完整、统一的依赖锁定文件，也不代表所有脚本已经在同一个 Python 解释器和同一套依赖版本中完成联合验证。**

| 用途 | Python | 组件版本 | 验证情况 |
|---|---|---|---|
| 静态图（pandas + matplotlib） | 3.14.3 | pandas 3.1.2、matplotlib 3.11.2、numpy 2.5.5 | 实际运行 `scripts/plot_matplotlib_charts.py` 成功 |
| 数据管道 / Plotly 交互图 | 3.14.3 | pandas 3.1.0rc0、numpy 2.5.4、plotly 7.1.0 | 实际运行 `scripts/run_pipeline.py` 成功 |
| DOCX 报告 | 3.12.14 | pandas 3.0.1、numpy 2.3.5、python-docx 1.2.0 | 实际生成 `reports/final_report.docx` |
| 来源 PDF 提取（历史环节） | — | pypdf 7.4.0 | 用于历史官方 PDF 文本提取；不是最终运行流水线的必经步骤 |

## 使用说明

- `requirements.txt` 是最低依赖要求；
- 本文件是组件版本参考，不能当作 `pip install -r` 的一键复现锁定文件；
- 要安装 Python 依赖，请使用 `pip install -r requirements.txt`；
- 不同脚本使用不同环境时，请分别查看 `docs/plotting_environment.md` 中的环境记录；
- LibreOffice Kit 不在上述 Python 组件中，它用于 DOCX → PDF 导出，需要单独配置。

## 重新核对版本

```bash
python -c "import sys,pandas,matplotlib; print(sys.version.split()[0], pandas.__version__, matplotlib.__version__)"
python -c "import plotly; print(plotly.__version__)"
python -c "import docx; print(docx.__version__)"
```
