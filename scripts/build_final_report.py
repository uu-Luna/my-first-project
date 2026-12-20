"""Build the final formal report DOCX. PDF export is done separately via LibreOffice Kit."""

from __future__ import annotations

from pathlib import Path

import pandas as pd
from docx import Document
from docx.enum.section import WD_ORIENT
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Pt, RGBColor

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "reports"
IMG = ROOT / "outputs/charts/png"

obs = pd.read_csv(ROOT / "data/raw/official_observations.csv", encoding="utf-8-sig")
audit = pd.read_csv(ROOT / "data/processed/observation_comparability_audit.csv", encoding="utf-8-sig")
std = pd.read_csv(ROOT / "data/processed/standardized_new_employment_2024.csv", encoding="utf-8-sig")
md = pd.read_csv(ROOT / "data/reference/metric_dictionary.csv", encoding="utf-8-sig")

NAVY = RGBColor(0x17, 0x36, 0x5D)
GRAY = RGBColor(0x5C, 0x67, 0x73)

doc = Document()
section = doc.sections[0]
section.page_width = Cm(21.0)
section.page_height = Cm(29.7)
section.top_margin = Cm(2.0)
section.bottom_margin = Cm(1.8)
section.left_margin = Cm(2.0)
section.right_margin = Cm(2.0)
normal = doc.styles["Normal"]
normal.font.name = "Calibri"
normal.font.size = Pt(10.5)
normal._element.rPr.rFonts.set(qn("w:eastAsia"), "微软雅黑")


def style_run(run, size=10.5, bold=False, color=None):
    run.font.size = Pt(size)
    run.bold = bold
    run.font.name = "Calibri"
    run._element.get_or_add_rPr().rFonts.set(qn("w:eastAsia"), "微软雅黑")
    if color:
        run.font.color.rgb = color


def para(text, size=10.5, bold=False, color=None, space_after=4):
    p = doc.add_paragraph()
    p.paragraph_format.space_after = Pt(space_after)
    p.paragraph_format.line_spacing = 1.15
    style_run(p.add_run(text), size, bold, color)
    return p


def bullet(text):
    p = doc.add_paragraph(style="List Bullet")
    p.paragraph_format.space_after = Pt(2)
    p.paragraph_format.line_spacing = 1.1
    style_run(p.add_run(text), 10.2)


def heading(text, level=1):
    h = doc.add_heading(level=level)
    h.paragraph_format.space_before = Pt(10)
    h.paragraph_format.space_after = Pt(6)
    style_run(h.add_run(text), 16 if level == 1 else 12.5, True, NAVY)


def shade(cell, fill="EDF2F8"):
    tcPr = cell._tc.get_or_add_tcPr()
    shd = OxmlElement("w:shd")
    shd.set(qn("w:val"), "clear")
    shd.set(qn("w:fill"), fill)
    tcPr.append(shd)


def table(headers, rows, widths=None):
    t = doc.add_table(rows=1, cols=len(headers))
    t.style = "Table Grid"
    for i, h in enumerate(headers):
        c = t.rows[0].cells[i]
        shade(c)
        c.paragraphs[0].text = ""
        style_run(c.paragraphs[0].add_run(str(h)), 9.5, True)
    for row in rows:
        cells = t.add_row().cells
        for i, v in enumerate(row):
            cells[i].paragraphs[0].text = ""
            style_run(cells[i].paragraphs[0].add_run("" if pd.isna(v) else str(v)), 9.2)
    if widths:
        for i, w in enumerate(widths):
            for row in t.rows:
                row.cells[i].width = Cm(w)
    doc.add_paragraph().paragraph_format.space_after = Pt(0)


def image(name, width=15.5):
    doc.add_picture(str(IMG / name), width=Cm(width))
    doc.paragraphs[-1].alignment = WD_ALIGN_PARAGRAPH.CENTER
    doc.paragraphs[-1].paragraph_format.space_after = Pt(4)


def page_break():
    doc.add_page_break()


# ---------------- Cover
p = doc.add_paragraph()
p.alignment = WD_ALIGN_PARAGRAPH.CENTER
p.paragraph_format.space_before = Pt(120)
style_run(p.add_run("中国省际就业服务与劳动力市场分析项目"), 25, True, NAVY)
p = doc.add_paragraph()
p.alignment = WD_ALIGN_PARAGRAPH.CENTER
style_run(p.add_run("China Provincial Employment Services & Labor Market Analytics"), 12, False, GRAY)
p = doc.add_paragraph()
p.alignment = WD_ALIGN_PARAGRAPH.CENTER
p.paragraph_format.space_before = Pt(30)
style_run(p.add_run("2024 年省际比较基准 · 最终研究报告"), 14, True)
p = doc.add_paragraph()
p.alignment = WD_ALIGN_PARAGRAPH.CENTER
p.paragraph_format.space_before = Pt(100)
style_run(p.add_run("数据截止：2026-12-20\n数据集收录：204 条（已核验 202 条；待二次核验 2 条） | 2024 年有官方观察省份：21 / 31 | 城镇新增就业主比较：19 / 31"), 10.5, False, GRAY)
page_break()

# ---------------- Summary
heading("项目摘要")
para("本项目以中国大陆 31 个省级行政区为研究框架（不含香港、澳门、台湾），以 2024 年为首个全国横向比较基准年度，围绕就业服务供给与就业支持、劳动力市场供求与结构、劳动权益与就业保障三个模块，以及贯穿其中的青年就业专题，建设可追溯的官方数据层和可复现的分析流程。")
para("数据集收录 204 条观察记录：其中已核验 202 条、待二次核验 2 条；按年份为 2024 年 190 条、浙江 2023 年历史观察 12 条、浙江 2025 年 2 条。指标字典 60 项，观察记录实际出现 55 项；来源目录记录 36 条，观察层实际引用 28 个来源。2024 年有官方统计观察的省级行政区 21/31，其中 19 省进入城镇新增就业 A/B 主比较面板；其余 10 省保留缺失，不填 0。A/B/C 等级与核验状态是两个不同维度。")
para("按逐条比较资格审计，A/B/C 分别为 79/16/109 条：A 级用于定义、对象、范围、单位和年度一致的已核验子集比较；B 级只做有限比较；C 级只用于地方专题。所有“19 省主比较”的结论都不是 31 省全国排名，也不是因果关系。")
para("主要发现：在 19 省城镇新增就业主比较面板中，广东 143.56 万人、江苏 143.02 万人居前；每万名年末常住人口对应的城镇新增就业仅 8 省有分母；补贴性职业技能培训与城镇新增就业的 Spearman ρ=0.406（n=10），仅作探索性线索；劳动争议、欠薪、公共就业服务机构、青年见习等指标存在显著口径差异，不能直接合并比较。")

# ---------------- 1
heading("1. 研究背景与研究问题")
para("就业服务供给、劳动力市场结构和劳动权益保障在省级层面存在显著差异，但公开数据的统计对象、统计范围、单位和发布口径并不统一。若直接对同名指标进行排名，容易把“数据披露差异”误读为“治理水平差异”。本项目优先解决数据可比性和证据追溯问题，再形成有限的省际比较。")
bullet("不同省份的就业服务供给有哪些差异？哪些指标可以比较？")
bullet("各地就业支持的重点群体和服务方式有什么不同？")
bullet("各省劳动力市场需求和岗位结构有哪些可用证据？")
bullet("青年就业见习、高校毕业生帮扶和培训有什么区域差异？")
bullet("劳动权益保障和劳动争议处理的数据能说明什么、不能说明什么？")
bullet("31 省研究覆盖情况如何？哪些地区仍缺官方年度资料？")

# ---------------- 2
heading("2. 数据来源与研究范围")
para("数据来源优先使用省级人社部门统计公报、省级国民经济和社会发展统计公报、政府官网原文及官方 PDF。每条正式观察保留地区、年份、原始/标准化指标、原始值/单位、标准值/单位、统计对象、统计范围、统计口径、来源名称、原始网址、来源等级、证据位置和核验状态。三级来源未进入正式层。")
para("研究范围为 31 个省级行政区。南京作为江苏省下辖城市，只作为城市案例，不代替江苏省级数据。新疆的部分核心就业指标包含新疆生产建设兵团数据，因此在主比较中以 C 级处理，不能与不含兵团的省级数据直接比较。")
para("正式观察覆盖与缺失：")
table(["项目", "当前值", "说明"], [
    ["31 省级行政区", "31", "研究框架完整，不含港澳台"],
    ["2024 年有官方观察省份", "21", "其余 10 省为缺失，不是 0"],
    ["2024 城镇新增就业主比较", "19", "河北、新疆为 C 级，不进主比较"],
    ["数据集收录观察记录", "204", "已核验202；待二次核验2；2024:190; 2023:12; 2025:2"],
    ["指标字典", "60", "正式观察实际出现 55 项"],
    ["来源目录 / 实际引用", "36 / 28", "实际引用数按 source_id 统计"],
    ["A/B/C 比较资格", "79/16/109", "A/B 合计 95 条"],
], widths=[5, 4, 7])

# ---------------- 3
heading("3. 指标体系与统计口径")
para("指标字典包含 60 项指标，覆盖就业结果、公共就业服务、招聘与岗位、人力资源市场供求、职业技能培训、青年就业、劳动争议、劳动监察、欠薪治理和人口分母。对于暂时无法从官方制度确认的定义，保留“待核验”，不确定统计对象和范围。")
core = [
    ("城镇新增就业人数", "年度累计；报告期内城镇累计新就业人员数与自然减员人数之差；不等于净增岗位/入职人数"),
    ("城镇失业人员再就业人数", "年度累计；城镇失业人员实现再就业；部分省份使用不同表述，需逐条核验"),
    ("就业困难人员就业人数", "年度累计；就业困难人员实现就业；上海原文为 76677 人，换算为万人"),
    ("城镇调查失业率", "年度平均；抽样调查口径，不是城镇登记失业率"),
    ("补贴性职业技能培训", "年度累计；政府补贴性培训人次；不同省是否含创业培训需核实"),
    ("劳动人事争议调解成功率", "年度；调解组织达成协议/和解及仲裁调解结案口径，具体分母需逐省核验"),
    ("劳动人事争议仲裁结案率", "年度；当期审结案件 /（上期末未结 + 当期立案受理）"),
    ("追发工资等待遇金额", "年度累计；执法追发金额，不是欠薪总额"),
    ("劳动保障监察案件", "年度累计；查处/办结口径，存在省份差异"),
]
table(["核心指标", "口径要点"], core, widths=[5.5, 10.5])

# ---------------- 4
heading("4. 数据质量与覆盖")
para("本项目按 2024 年城镇新增就业主比较面板的覆盖情况统计：21 省有 2024 年新增就业观察，其中 19 省为 A/B 级，河北 89.92 万人、新疆 48.32 万人为 C 级（新疆含兵团数据；河北待口径复核），不进入主比较。")
core_cov = [
    ("城镇新增就业", 21, 19, "河北、新疆为 C 级"),
    ("失业人员再就业", 16, 14, "2 条 C 级"),
    ("就业困难人员就业", 14, 12, "2 条 C 级"),
    ("城镇调查失业率", 7, 7, "仅 7 省有同口径记录"),
    ("补贴性职业技能培训", 11, 10, "1 条 C 级"),
    ("调解成功率", 9, 8, "1 条 C 级"),
    ("仲裁结案率", 10, 9, "1 条 C 级"),
    ("追发工资等待遇金额", 10, 8, "B 级有限比较"),
    ("劳动保障监察案件", 7, 5, "B 级有限比较"),
]
table(["2024 年核心指标", "全部观察省份", "A/B 省份", "备注"], core_cov, widths=[5.5, 3.5, 3.2, 3.8])
para("2023—2024 连续面板尚未建立：2023 年仅浙江 12 条历史观察，2025 年仅浙江 2 条待二次核验观察（不进入A/B主比较、不用于趋势）；跨年度连续性审计全部为 trend_use_approved=false。当前不能用 2023/2024 数据拼接连续趋势线。")
image("06_data_quality.png", 14.0)
image("07_year_coverage.png", 12.5)

# ---------------- 5
heading("5. 全国就业服务供给分析")
para("在 19 省 A/B 主比较面板中，城镇新增就业绝对规模前五为广东 143.56 万、江苏 143.02 万、山东 124.50 万、河南 120.19 万、浙江 118.33 万。该排序只代表已核验的 19 省样本，不是 31 省全国排名。绝对规模受人口基数、经济规模、产业结构和统计制度影响，不能直接判断就业治理绩效。")
image("01_new_employment_2024.png", 15.5)
image("03b_reemployment_difficult.png", 15.0)
image("09_china_new_employment_map.png", 15.0)
para("人口标准化：仅 8 省有已核验年末常住人口分母。上海 250.66、浙江 177.41、江苏 167.75、湖北 160.25、北京 136.95、福建 126.64、山东 123.51、湖南 122.04（每万名常住人口新增就业）。16—59 岁人口分母仅在山东（215.21）和湖南（208.79）有同页公开数据。需要强调：这不是就业率，不能解释为青年就业机会。")
image("02_standardized_2024.png", 14.0)
para("就业服务供给的地方指标（公共就业服务人次、招聘会、岗位发布、就业驿站、零工市场、公益岗位等）多以 C 级保留，原因是统计对象、统计范围、合计口径或单位不一致。它们用于地方专题和业务解释，不进入跨省排名。")

# ---------------- 6
heading("6. 劳动力市场供求与结构")
para("2024 年有已核验城镇调查失业率记录的省份为北京 4.1%、上海 4.2%、浙江 4.5%、湖北 5.3%、四川 5.3%、重庆 5.3%、云南 5.0%（不同地区抽样调查样本，不能与登记失业率混用）。公共就业服务市场供求、登记求职和求人倍率尚未形成 31 省同口径面板；求人倍率只能解释为公共就业服务机构重点调查的岗位需求/登记求职比，不代表全社会劳动力市场。")
image("08_unemployment_2024.png", 14.0)
para("公共就业服务市场统计采用重点调查。行业岗位需求、不同职业岗位需求、不同学历/技能等级需求和制造业/服务业用工需求目前不足以做 31 省同口径比较，保留为后续专项报告检索方向。")

# ---------------- 7
heading("7. 青年就业专题")
para("青年就业不是独立第四模块，而是贯穿三个模块的交叉专题。当前已核验的青年指标包括青年就业见习岗位、见习人数、见习人次、离校未就业高校毕业生实名登记、毕业生帮扶就业、长期失业青年就业创业等。岗位数、人数、人次口径不同，均为 C 级地方专题，不能相加或排名。")
image("05a_youth_posts.png", 13.0)
image("05b_youth_participants.png", 13.0)
para("示例：2024 年山东 16.8 万个见习岗位、浙江 12.01 万个、辽宁 3.2 万个（岗位数，万个）；江苏 6.75 万人、四川 2.52 万人、重庆 3.30 万人（见习人数，万人）；安徽 3.91 万人次（人次）。这些不能直接比较，也不能用见习岗位数推断实际见习人数或青年就业率。")
para("高校毕业生帮扶数据以“实名登记离校未就业毕业生”为分母。四川 2024 年实名登记 12.89 万人、帮扶实现就业创业 12.28 万人，占登记总数 95.2%；这是登记未就业毕业生的帮扶率，不是全体高校毕业生就业率。")

# ---------------- 8
heading("8. 劳动权益保障专题")
para("当前正式层包含调解成功率、仲裁结案率、追发工资等待遇金额、劳动保障监察案件、欠薪线索、欠薪案件、仲裁立案、仲裁审结等指标。必须区分：仲裁、调解、劳动保障监察和欠薪线索是不同业务范围；劳动争议案件合计数通常是调解+仲裁合计，不能与单独仲裁立案数比较；追发工资金额不等于欠薪总额，欠薪线索不等于确认欠薪案件。")
image("04_labor_rights_rates.png", 15.0)
para("示例：广东劳动人事争议 95.96 万件为各级调解组织和仲裁机构合计办理；江苏仲裁机构立案 12.26 万件、调解组织调处 33.2 万件分列；安徽 72617 件为调解仲裁机构共办理。三者业务范围不同，不能直接比较。调解成功率和仲裁结案率只是流程结果，不代表劳动权益保障总体水平。")

# ---------------- 9
heading("9. 省际差异和区域特征")
para("广东：大规模就业服务网络和重点企业用工服务发达，公开指标包含就业驿站、零工市场、公共就业服务人次、重点企业招聘岗位等；劳动争议 95.96 万件为调解+仲裁合计，必须按合并口径理解。")
para("江苏：公共就业服务较细，仲裁立案与调解组织调处分别公布，数字服务、招聘服务较丰富；不能把司法/仲裁单列数与合并口径省份比较。")
para("浙江：数字化就业服务与零工岗位归集突出；2024 年“浙里就业”为 13.45 万家用工主体归集 208.37 万个零工岗位，帮助 27.76 万人次实现就业；岗位归集数不等于实际就业人数。")
para("山东：城乡公益性岗位、青年见习岗位规模较大；公益性岗位和见习岗位是服务供给/岗位开发，不等于新增就业。")
para("四川：实名登记离校未就业高校毕业生 12.89 万人、帮扶 12.28 万人，95.2% 是登记口径；青年见习人数 2.52 万人。")
para("东北与西部：辽宁招聘会和岗位需求信息公开；黑龙江实名制登记未就业高校毕业生；吉林 2024 年人社公报提供新增就业、再就业、困难人员、仲裁、调解、追发工资等；重庆和新疆公报补充了共同就业指标和地方专题指标；新疆核心指标含兵团，不进入主比较。")
para("上述差异更多反映产业结构、人口流动、服务体系和数据公开布局；不能直接推断治理水平高低。")

# ---------------- 10
heading("10. 主要发现与解释")
bullet("19 省主比较面板中，广东、江苏、山东、河南、浙江新增就业规模居前；但绝对规模受经济总量和人口基数影响，不能直接判断就业治理效果。")
bullet("仅 8 省有年末常住人口分母；16—59 岁分母仅山东、湖南；标准化指标不是就业率。")
bullet("补贴性职业技能培训与城镇新增就业的 Spearman ρ=0.406（n=10；样本：上海、吉林、四川、安徽、山东、广东、江苏、湖北、辽宁、黑龙江；A/B级、两指标同时非缺失；代码 scripts/correlation_audit.py），样本量小，相关分析只作探索性线索，不能解释为因果。")
bullet("就业服务供给的地方指标、青年见习、劳动争议案件、欠薪线索等存在严重口径差异，主要进入地方专题，不进入共同排名。")
bullet("2024 年有官方观察的省份为 21/31，城镇新增就业主比较为 19/31；其余 10 省缺失，不能形成 31 省全国结论。")
bullet("数据公开程度代理与治理水平不是同一概念；本项目按检索覆盖度构造的是数据可得性代理。")

# ---------------- 11
heading("11. 数据局限")
bullet("31 省中仍只有 21 省有 2024 年官方观察，且不同指标覆盖不一致；缺失不等于没有数据，而是本轮未取得符合标准的官方原文。")
bullet("2023—2024 连续面板未建立；浙江 2023 年数据是历史观察，2025 年数据待二次核验，不能拼接连续趋势。")
bullet("新疆部分核心就业指标含兵团数据，河北 2024 部分指标待口径复核，均未进入主比较。")
bullet("公共就业服务市场供求、行业岗位需求、青年求职与岗位需求等 31 省同口径面板仍不完整。")
bullet("部分省级公文只公布地方特色指标；统计对象、单位、统计范围可能不同，需逐条核验。")
bullet("相关性分析样本较小、变量受经济结构和政策共同影响，不能用于预测或因果推断。")
bullet("南京城市案例的数据未与江苏省级数据混合；城市案例与省级面板的覆盖范围不同。")

# ---------------- 12
heading("12. 结论与政策启示")
para("第一，省际就业统计最重要的工作不是简单排名，而是先建立指标定义、统计对象、范围、单位、周期和来源的可追溯审计。第二，就业服务供给差异需要结合服务业态、制造业用工、人口流动和公共就业服务能力解释；绝对规模与人口标准化指标应同时呈现。第三，青年就业支持应区分见习岗位、见习人数、见习人次和登记未就业毕业生帮扶率，避免把一个指标当作全部青年就业结果。第四，劳动权益指标应把仲裁、调解、监察和欠薪线索分开，并将案件量理解为受理/执法规模，而不是权益保障水平本身。")
para("对数据使用者，建议将 19 省主比较面板作为有限样本分析，不能外推全国；对政策研究者，优先补齐其余 10 省的官方年度公报、2023 年面板和公共就业服务市场专项资料；对求职作品展示，本项目最有价值的部分是数据分层、指标口径审计、A/B/C 比较资格、证据追溯和诚实的样本边界。")

# ---------------- Appendix
heading("附录")
para("A. 主要文件：README、docs/project_progress.md、docs/project_status_audit.md、docs/comparability_audit.md、docs/source_catalog.md、data/reference/metric_dictionary.csv、data/raw/official_observations.csv、data/processed/china_employment.sqlite、tests/test_pipeline.py。")
para("B. 来源：正式观察层实际引用 28 个来源；来源目录 36 条。正式观察以政府统计公报、人社部门公报及政府官网公开信息为依据。具体来源形式、证据位置、核验状态和比较资格均逐条记录；证据位置包括网页正文、PDF 关键词定位页码和统计指标表。")
para("C. 主要指标口径：请见 data/reference/metric_dictionary.csv 及 docs/metric_dictionary_methodology.md；50+ 项指标的定义、统计对象、范围、周期、标准单位、原始单位、分子分母、排除条件和已知限制均保留；对无法确认的定义保留“待核验”。")
para("D. 复现：pip install -r requirements.txt；python scripts/run_pipeline.py；python -m unittest discover -s tests -v；看板：outputs/dashboard/index.html。")

doc.save(OUT / "final_report.docx")
print("saved", OUT / "final_report.docx")
