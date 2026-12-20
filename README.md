# China Provincial Employment Services & Labor Market Analytics

> 面向中国大陆 31 个省级行政区（不含港澳台）的就业服务、劳动力市场与劳动权益分析项目。
> **当前版本已完成数据工程、SQL、口径审计、图表和研究报告。数据集收录 204 条观察记录：已核验 202 条、待二次核验 2 条；覆盖 21 个省份的 2024 年官方观察，其中 19 省进入 2024 城镇新增就业 A/B 主比较；河北、新疆等C级记录仅作地方专题。没有编造或用第三方数据补齐。**

## 新会话阅读顺序

1. 本 `README.md`：项目定位、研究范围、主要结论；
2. `docs/final_acceptance.md`：最终验收结果与数据口径；
3. `docs/plotting_environment.md` 与 `docs/component_versions.md`：Python 环境、组件版本、LibreOffice Kit 与复现步骤；
4. 指标字典、数据来源目录和可比性审核：`data/reference/metric_dictionary.csv`、`docs/source_catalog.md`、`docs/comparability_audit.md`；
5. `docs/checkpoints/` 与 `docs/project_progress.md`：项目历史进度与研究过程；
6. `scripts/`、`src/`、`sql/`：具体实现。

旧审计文档只用于了解项目历史，不代表当前状态。

## 这个项目解决什么问题

就业统计常被直接横向排名，但大量省级数据存在：

- 统计口径不同：调解+仲裁合计 vs 仲裁单列；机构数 vs 窗口数；
- 单位不同：见习岗位数 vs 见习人数 vs 见习人次；
- 分母不同：全体毕业生 vs 实名登记未就业毕业生；
- 过程/结果混淆：仲裁结案率、追发金额不能直接解释为劳动权益保障水平。

本项目不追求把 31 省“凑齐”，而是先把**可用官方数据、指标口径、来源和缺失**建成可追溯的层，再在严格口径下做比较。

## 当前数据规模（2024 基准；另含历史观察）

| 项目 | 数量 |
|---|---:|
| 省区市清单 | 31 |
| 指标字典 | 60 |
| 来源目录记录 | 36 条 |
| 来源层实际引用 | 28 个 |
| 数据集收录观察记录 | 204 条（已核验 202 条；待二次核验 2 条；2024 年 190 条，浙江 2023 年历史 12 条，浙江 2025 年 2 条） |
| 有2024年官方统计观察的省级行政区 | **21 / 31**（含河北C级观察） |
| 进入2024主比较面板的省级行政区 | **19 / 31**（河北、新疆暂不参与比较；新疆三项就业核心指标包含兵团数据） |
| 官方共同比较指标 | 9 个候选（主要面板） |
| 尚无2024年正式观察的省级行政区 | 10（地图中灰色，不填 0） |

2024 年城镇调查失业率有已核验 A 级记录的 7 省：北京 4.1%、上海 4.2%、浙江 4.5%、湖北 5.3%、四川 5.3%、重庆 5.3%、云南 5.0%（单位：%；调查失业率不是登记失业率）。

已收录省份：北京、天津、上海、浙江、辽宁、黑龙江、吉林、福建、湖南、河南、江苏、安徽、湖北、山东、四川、广东、河北、重庆、新疆、山西、云南。河北目前3条观察待口径复核；新疆新增15条官方观察，其中三项就业核心指标明确包含新疆生产建设兵团，其余为地方服务/培训/劳动权益指标，均不纳入A/B主比较。

## 主要发现

1. **2024 新增就业绝对规模**在当前19省主比较面板中，广东143.56万人、江苏143.02万人居前；这不是31省全国排名。
2. **标准化仅 8 省有分母**：每万名年末常住人口对应城镇新增就业，上海 250.66、浙江 177.41、江苏 167.75、湖北 160.25、北京 136.95、福建 126.64、山东 123.51、湖南 122.04。该指标不是“就业率”。
3. 就业服务供给与就业结果的探索性 Spearman 相关：**培训 vs 新增就业 ρ=0.406，n=10**，不足以支持简单的正向因果；其他相关（如新增就业 vs 调解成功率 0.857，n=8）也不能过度解释。
4. 口径问题显著：广东劳动人事争议 95.96 万件是**调解+仲裁合计**，江苏仲裁立案 12.26 万件与调解组织调处 33.2 万件分开公布；不能直接比。
5. 数据公开程度：本项目按目标指标能拿到官方原文的数量构造代理，四川 10/10、山东/江苏/辽宁 9/10、安徽/广东/浙江 8/10、吉林 7/10、湖北 6/10、上海/黑龙江 4/10、北京/福建 2/10、天津/湖南 1/10；**这种“0/10”不等于当地没有数据，只表示本轮未核验到原文**。

详细报告： [reports/national_analysis.md](reports/national_analysis.md) · [reports/regional_analysis.md](reports/regional_analysis.md)

## 项目结构


china-employment-analytics/
├── .gitignore
├── README.md
├── requirements.txt
├── data/
│   ├── raw/
│   │   ├── official_observations.csv
│   │   ├── national_trend.csv
│   │   └── downloads/               # 官方 PDF/DOCX 原文缓存
│   ├── staging/observations_clean.csv
│   ├── processed/                   # 派生 CSV、SQLite、审计表、相关性输出
│   └── reference/                   # 省份、指标字典、人口、地图底图、前期交接清单
├── sql/
│   ├── schema.sql
│   ├── transformations.sql
│   └── analytics.sql
├── src/china_employment/
│   ├── config.py
│   ├── ingest.py
│   ├── validate.py
│   ├── analyze.py
│   └── visualize.py
├── scripts/                         # 数据生成、审计、图表、看板、报告脚本
│   ├── plot_matplotlib_charts.py
│   ├── build_dashboard.py
│   ├── build_final_report.py
│   ├── correlation_audit.py
│   └── ...
├── docs/                            # 研究框架、字典方法、口径审计、验收、历史检查点
│   ├── final_acceptance.md
│   ├── correlation_method.md
│   ├── plotting_environment.md
│   ├── checkpoints/
│   └── ...
├── reports/
│   ├── final_report.docx
│   ├── final_report.pdf
│   ├── national_analysis.md
│   ├── regional_analysis.md
│   └── province_research_coverage.csv
├── outputs/
│   ├── dashboard/index.html
│   └── charts/
│       ├── png/                     # matplotlib PNG
│       ├── svg/                     # matplotlib SVG
│       └── html/                    # Plotly 交互 HTML
└── tests/test_pipeline.py
```

## SQL分析层（第九轮增强）

SQLite当前包含8个视图。除原有清洗视图、31省面板、标准化与缺失视图外，新增：

- `v_metric_coverage_2024`：并列统计已收录指标数、A/B可比较指标数、C级/排除指标数，避免把地方专题披露误作跨省可比覆盖。
- `v_source_quality_2024`：按省份和来源列出来源等级、逐条核验状态及可比较/排除观察数。

## 跨年度连续性审计（第十轮增强）

新增 `data/processed/cross_year_continuity_audit.csv` 和 SQLite 视图 `v_cross_year_continuity_candidates`，并新增 `v_province_comparison_eligibility` 汇总各省2024观察数与A/B准入状态。当前识别到浙江9条同一地区、同一指标代码跨年重复出现的候选序列；所有序列 `trend_use_approved=false`。单位一致只是必要条件，不代表定义、统计对象、统计范围和统计制度一致。尤其浙江2025年两条记录来自统计局综合统计公报，当前仍为待二次核验状态，不自动与2023/2024人社事业公报连成趋势。SQL同步导出 `sql_cross_year_continuity_candidates.csv`。

管道同时导出 `data/processed/sql_metric_coverage_2024.csv` 和 `data/processed/sql_source_quality_2024.csv`，可用于检查SQL结果与原始观察的一致性。

## 运行环境与依赖

### Python 数据处理、图表和报告

`requirements.txt` 只负责 Python 依赖，包含 pandas、numpy、plotly、pypdf、matplotlib、python-docx：

```bash
pip install -r requirements.txt
```

具体组件版本和验证环境见 `docs/plotting_environment.md` 与 `docs/component_versions.md`。文件 `docs/component_versions.md` 是组件版本参考，**不是完整、统一的依赖锁定文件**。

### DOCX 与 PDF

- `scripts/build_final_report.py` 用 python-docx 生成 `reports/final_report.docx`；
- `reports/final_report.pdf` 需要用外部 **LibreOffice Kit** 把 DOCX 导出；
- **LibreOffice Kit 不属于 Python requirements.txt，需要单独安装或配置**。未安装时，数据处理、SQLite、Matplotlib 静态图、Plotly 交互图和 HTML 看板仍可运行，DOCX 仍可生成，但当前流程不会自动生成 PDF；
- 本仓库不内置固定本机路径或自动调用 LibreOffice Kit 的脚本，请使用你环境中已配置的 LibreOffice Kit 导出。

### 推荐复现步骤

```bash
python -m venv .venv
# Windows: .venv\Scripts\activate
# macOS/Linux: source .venv/bin/activate
pip install -r requirements.txt
python scripts/run_pipeline.py
python scripts/plot_matplotlib_charts.py
python scripts/build_dashboard.py
python scripts/build_final_report.py
python -m unittest discover -s tests -v
```

如果还要复算 Spearman 相关：

```bash
python scripts/correlation_audit.py
```

如果还要生成 PDF，再用已配置的 LibreOffice Kit 将 `reports/final_report.docx` 导出为 `reports/final_report.pdf`。

> 说明：上面的命令展示的是推荐执行顺序，不代表所有脚本已经在同一个 Python 解释器和同一套依赖版本中完成联合验证。静态图、数据管道/Plotly、DOCX 报告使用过不同的组件环境；具体组件环境和版本参见 `docs/plotting_environment.md` 和 `docs/component_versions.md`。当前项目不宣称已实现一键统一环境复现。


输出：
- `data/processed/*.csv`
- `data/processed/china_employment.sqlite`
- `outputs/charts/html/01` 至 `08` 共 8 个交互式 HTML 图
- `outputs/charts/png/`、`outputs/charts/svg/` 静态图
- `outputs/dashboard/index.html` 统一看板
- `reports/national_analysis.md`、`reports/regional_analysis.md`

## 数据来源

项目以政府统计公报、人社部门公报及政府官网公开信息为主要数据来源，并逐条记录来源形式、核验状态和跨省比较资格。对于仅取得官方页面检索摘录、尚未取得完整原文的记录，单独标注为“待二次核验”，不直接视为已完成核验的数据；C级与A/B级主比较保持分离。每条观察保留 `source_title`、`source_url`、`source_tier`、`evidence_quote` 等字段。完整来源表见 [docs/source_catalog.md](docs/source_catalog.md)。

## 局限

- 10 省尚无2024正式观察，且主比较面板仅19省；不能做31省全国排名/全国平均；
- 历史面板未逐省补齐；目前省级历史序列主要集中于浙江，尚未批准任何省级指标用于跨年趋势推断；
- 部分指标的统计对象/单位/口径差异很大，已降级为地方专题；
- 数据公开程度评价仅反映本轮检索结果，不等于官方信息公开水平；
- 浙江 2024 人社公报已从官方 PDF 核验并进入正式层；南京2021—2025城市案例已核验25条；浙江2023年已补入12条历史观察但跨年口径审核待完成；浙江2025年已找到省统计局联合发布的统计公报检索页面；新增2条待二次核验历史观察，尚未取得全文完成逐句复核，且不等同于人社事业统计公报。

## 数据来源与公开使用说明

本项目的数据来源为政府统计公报、人社部门公报和政府官网公开页面，引用时请保留来源、原始网址和来源等级。地图底图来自 DataV 公开 GeoJSON；商业转载或再分发前，请自行核对该底图及官方数据的授权条款。项目不包含个人账号、API Key、Token 或本地凭证。



### 第十二轮数据扩充（2026-12-17）

- 新增山西2024年6条观察：城镇新增就业47.03万人、城镇失业人员再就业18.57万人、就业困难人员就业3.77万人进入A类共同指标；公共就业服务机构142家、就业服务278.33万人次列C类；登记招聘216.73万人次因统计单位/渠道可比性不足列C类。来源为山西省人社厅公报发布信息及山西省政府网转载正文。
- 新增云南2024年3条观察：城镇新增就业51.03万人、城镇调查失业率5.0%来自云南省统计公报；城镇失业人员再就业16.77万人来自云南省人社厅与省统计局联合发布的人社事业统计公报。
- 本轮数据集收录204条（已核验202条、待二次核验2条）；2024年观察190条；浙江2023历史观察12条、浙江2025待二次核验2条。2024年有观察省份21/31；新增就业A/B主比较覆盖19/31。A/B/C记录79/16/109。
- 云南人社专项公报官方发布通知可访问，但PDF下载端在本轮运行环境未能直接获取；该项数值通过公报索引文本核对，保留官方通知作为正式来源链接，后续需保存官方PDF原件及页码证据。


### 第十三轮来源追踪补充

第十三轮对广西、江西、甘肃、内蒙古开展来源追踪。由于部分指标目前只有第三方全文索引、媒体转述或统计公报转载摘录，尚未取得相应人社部门原始公报页面/附件，因此没有将这些线索新增为正式观察。详见 `docs/round13_research_leads.csv`。


## 最终交付物（2026-12-20）

- 统一看板：`outputs/dashboard/index.html`（支持省份、年份、指标、比较级别筛选观察明细表）
- 静态图表：`outputs/charts/png/`（11 张 PNG）、`outputs/charts/svg/`（6 张 SVG）、`outputs/charts/html/`（8 张交互式 HTML）
- 正式研究报告：`reports/final_report.docx`、`reports/final_report.pdf`（LibreOffice Kit 导出，10页）
- 数据库：`data/processed/china_employment.sqlite`（204 条观察记录：202 已核验、2 待二次核验；8 个视图）
- 验收记录：`docs/final_acceptance.md`
- 数据与结论范围：31 省研究框架；2024 年 21 省有官方观察、19 省进入城镇新增就业 A/B 主比较；数据集收录 204 条记录（已核验 202、待二次核验 2）、60 个指标字典条目、28 个实际引用来源；A/B/C=79/16/109。
- 看板中的“全国”仅指已核验省份子集；不支持 31 省全国排名、全国平均或因果结论。


### 最终交付生成命令

```bash
python scripts/run_pipeline.py
python scripts/plot_matplotlib_charts.py
python scripts/build_dashboard.py
python scripts/build_final_report.py
python -m unittest discover -s tests -v
```

`final_report.pdf` 通过 LibreOffice Kit 将 `reports/final_report.docx` 导出；需要 Office sidecar。`plot_matplotlib_charts.py` 使用 pandas + matplotlib 生成 PNG/SVG（请使用安装 pandas/matplotlib 的 Python 3.14；本次运行记录见 docs/plotting_environment.md）；`build_dashboard.py` 生成静态看板；`build_final_report.py` 生成 DOCX；`correlation_audit.py` 复算 Spearman。

# my-first-project

 5972d6151c4198bf1f294a009252abbdef751fc0
