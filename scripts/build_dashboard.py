"""Build the unified static HTML dashboard.

All values are read from the processed data; PNG charts are exported separately by
plot_matplotlib_charts.py. Filters operate on the full 204-observation audit table.
"""

from __future__ import annotations

import json
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "outputs/dashboard"
OUT.mkdir(parents=True, exist_ok=True)

obs = pd.read_csv(ROOT / "data/raw/official_observations.csv", encoding="utf-8-sig")
audit = pd.read_csv(ROOT / "data/processed/observation_comparability_audit.csv", encoding="utf-8-sig")
md = pd.read_csv(ROOT / "data/reference/metric_dictionary.csv", encoding="utf-8-sig")
coverage = pd.read_csv(ROOT / "reports/province_research_coverage.csv", encoding="utf-8-sig")
source = pd.read_csv(ROOT / "docs/source_catalog.csv", encoding="utf-8-sig")

# Build compact rows for the filter table.
name_map = dict(zip(md["metric_code"], md["metric_name"]))
rows = []
for _, r in audit.iterrows():
    rows.append({
        "region": r["region"], "year": int(r["year"]),
        "metric": name_map.get(r["metric_code"], r["metric_code"]),
        "value": None if pd.isna(r["standard_value"]) else float(r["standard_value"]),
        "unit": "" if pd.isna(r["standard_unit"]) else str(r["standard_unit"]),
        "level": r["comparability_level"], "source": r["source_id"],
    })
data = {
    "rows": rows,
    "provinceOptions": sorted(set(r["region"] for r in rows)),
    "yearOptions": sorted(set(r["year"] for r in rows)),
    "metricOptions": sorted(set(r["metric"] for r in rows)),
}
# Summary figures
n_obs = len(obs); n_2024 = int((obs["year"] == 2024).sum())
n_prov = obs.loc[obs["year"] == 2024, "region"].nunique()
n_main = audit[(audit["year"] == 2024) & (audit["metric_code"] == "new_urban_employment") & (audit["comparability_level"].isin(["A", "B"]))]["region"].nunique()
abc = audit["comparability_level"].value_counts().to_dict()
n_sources = obs["source_id"].nunique()
n_verified = int(obs["verification_status"].astype(str).str.startswith("已核验").sum())
n_pending = int(len(obs) - n_verified)
n_metrics = len(md)
n_coverage_2024 = int((obs["year"] == 2024).sum())

html = f"""<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>中国省际就业服务与劳动力市场分析 · 2024</title>
<style>
:root{{--ink:#1f2933;--muted:#5c6773;--line:#e6e9ee;--bg:#f5f7fa;--blue:#235f9e;--teal:#1d8a80;--orange:#c97825;--gray:#8b949e;}}
*{{box-sizing:border-box}} body{{margin:0;font-family:"Microsoft YaHei","SimHei",Arial,sans-serif;color:var(--ink);background:var(--bg);line-height:1.7}}
header{{background:linear-gradient(120deg,#17324f,#235f9e);color:#fff;padding:36px 6vw 30px}}
header h1{{margin:0 0 8px;font-size:30px;letter-spacing:1px}} header p{{margin:4px 0;color:#dce8f6;font-size:14px}}
main{{max-width:1500px;margin:0 auto;padding:26px 5vw 80px}} h2{{font-size:22px;margin:36px 0 12px;border-left:6px solid var(--blue);padding-left:12px}}
h3{{font-size:17px;margin:20px 0 8px}} p.muted,.muted{{color:var(--muted);font-size:13px}}
.cards{{display:grid;grid-template-columns:repeat(6,minmax(0,1fr));gap:12px;margin:18px 0}}
.card{{background:white;border:1px solid var(--line);border-radius:10px;padding:14px 14px}}
.card b{{display:block;font-size:25px;color:var(--blue)}} .card span{{color:var(--muted);font-size:12px}}
.panel{{background:#fff;border:1px solid var(--line);border-radius:12px;padding:18px;margin:14px 0;box-shadow:0 1px 2px rgba(0,0,0,.03)}}
.grid2{{display:grid;grid-template-columns:1fr 1fr;gap:16px}} .grid3{{display:grid;grid-template-columns:repeat(3,1fr);gap:14px}}
img{{width:100%;height:auto;border:1px solid var(--line);border-radius:6px;background:#fff}}
.note{{background:#fff8e8;border-left:5px solid var(--orange);padding:10px 14px;border-radius:4px;font-size:13px}}
.filters{{display:flex;flex-wrap:wrap;gap:10px;align-items:end;margin-bottom:12px}}
.filters label{{display:flex;flex-direction:column;font-size:12px;color:var(--muted);gap:4px}}
select,input{{font:inherit;padding:7px 9px;border:1px solid #ccd3dc;border-radius:5px;min-width:140px;background:white}}
table{{border-collapse:collapse;width:100%;font-size:12.5px}} th,td{{border-bottom:1px solid var(--line);padding:7px 8px;text-align:left;vertical-align:top}} th{{background:#f2f5f9;position:sticky;top:0}}
.table-wrap{{max-height:460px;overflow:auto;border:1px solid var(--line);border-radius:8px}}
.badge{{display:inline-block;padding:1px 7px;border-radius:10px;font-size:11px}} .A{{background:#dceaf9;color:#1d4f85}} .B{{background:#d9f0ec;color:#14695f}} .C{{background:#f8e3c9;color:#93530f}}
nav a{{color:#fff;text-decoration:none;margin-right:18px;font-size:13px}} footer{{color:var(--muted);font-size:12px;margin-top:30px}}
@media(max-width:900px){{.cards{{grid-template-columns:repeat(2,1fr)}}.grid2,.grid3{{grid-template-columns:1fr}}}}
</style>
</head>
<body>
<header>
<h1>中国省际就业服务与劳动力市场分析</h1>
<p>China Provincial Employment Services &amp; Labor Market Analytics · 2024 年省际比较基准</p>
<p>中国大陆 31 个省级行政区（不含港澳台） · 数据以已核验官方原文为准</p>
<nav><a href="#overview">概览</a><a href="#service">就业服务</a><a href="#market">劳动力市场</a><a href="#youth">青年就业</a><a href="#rights">劳动权益</a><a href="#data">数据质量与来源</a><a href="#filter">省级观察筛选</a></nav>
</header>
<main>
<section id="overview">
<h2>研究概览</h2>
<div class="cards">
<div class="card"><b>31</b><span>省级行政区研究范围</span></div>
<div class="card"><b>{n_prov}</b><span>2024 年有官方观察的省份</span></div>
<div class="card"><b>{n_main}</b><span>2024 城镇新增就业 A/B 主比较</span></div>
<div class="card"><b>{n_obs}</b><span>正式观察（全部年份）</span></div>
<div class="card"><b>{n_metrics}</b><span>指标字典条目</span></div>
<div class="card"><b>{n_sources}</b><span>正式观察实际引用来源</span></div>
</div>
<p class="muted">数据集收录观察记录：{n_obs} 条；已核验观察记录：{n_verified} 条；待二次核验观察记录：{n_pending} 条。年份构成：2024 年 {n_2024} 条；2023 年浙江历史观察 12 条；2025 年浙江待二次核验 2 条。A/B/C = {abc.get('A',0)}/{abc.get('B',0)}/{abc.get('C',0)}；A/B 合计 95 条；A/B/C 与核验状态是两个维度。</p>
<div class="grid2">
<div class="panel"><h3>2024 年城镇新增就业：省级分布</h3><img src="../charts/png/09_china_new_employment_map.png" alt="2024城镇新增就业地图"><p class="muted">仅 21 省有 2024 新增就业观察；其中 19 省 A/B 主比较，河北、新疆 C 级；其余 10 省灰色为缺失。</p></div>
<div class="panel"><h3>2024 年城镇新增就业：19 省 A/B 主比较</h3><img src="../charts/png/01_new_employment_2024.png" alt="19省新增就业"><p class="muted">不是 31 省全国排名；绝对规模受人口、经济规模影响，需结合标准化指标。</p></div>
</div>
<div class="note">核心限制：2024 年有正式观察的省份为 {n_prov}/31，且各指标覆盖不一致。所有“全国”表述均限定为“已核验省份子集”；不能用本看板判断 31 省全国就业治理绩效。</div>
</section>

<section id="service">
<h2>一、就业服务供给与就业支持</h2>
<div class="grid3">
<div class="panel"><h3>绝对规模</h3><img src="../charts/png/01_new_employment_2024.png" alt="新增就业"></div>
<div class="panel"><h3>人口标准化</h3><img src="../charts/png/02_standardized_2024.png" alt="标准化"></div>
<div class="panel"><h3>培训与新增就业</h3><img src="../charts/png/03_training_vs_new_employment.png" alt="培训与新增就业"></div>
</div>
<div class="grid2">
<div class="panel"><h3>失业人员再就业与就业困难人员就业（分层比较）</h3><img src="../charts/png/03b_reemployment_difficult.png" alt="再就业与困难人员"></div>
<div class="panel"><h3>口径说明</h3><p>两个指标口径不同、覆盖省份不同，分别成图，不把未覆盖省份补为0，也不相加为“就业支持总量”。</p><p class="muted">来源：official_observations.csv；仅A/B级记录；样本数见图中标题。</p></div>
</div>
<p class="muted">标准化仅覆盖 8 省；每万名常住人口新增就业不是就业率。培训 × 新增就业的 Spearman ρ=0.406（n=10），属于探索性结果，不能解释为因果关系。广东、江苏等地的人社公报还披露了公共就业服务人次、招聘会、就业驿站、零工市场等地方服务指标；这些指标多列 C 级，仅用于地方专题。</p>
</section>

<section id="market">
<h2>二、劳动力市场供求与结构</h2>
<div class="grid2">
<div class="panel"><h3>城镇调查失业率</h3><img src="../charts/png/08_unemployment_2024.png" alt="城镇调查失业率"></div>
<div class="panel"><h3>覆盖与口径说明</h3><p>2024 年只有 7 省有已核验的城镇调查失业率观察：北京 4.1%、上海 4.2%、浙江 4.5%、湖北 5.3%、四川 5.3%、重庆 5.3%、云南 5.0%。城镇调查失业率是抽样调查指标，不是城镇登记失业率；不同抽样范围和调查制度不能混用。</p><p class="muted">公共就业服务市场供求、登记求职与求人倍率在本项目中尚未形成 31 省同口径面板；任何单省“求人倍率”只能解释为公共就业服务机构市场供求的重点调查口径，不代表全社会劳动力市场。</p></div>
</div>
</section>

<section id="youth">
<h2>三、青年就业专题（贯穿模块，不是第四模块）</h2>
<div class="grid2">
<div class="panel"><h3>青年就业见习岗位（万个）</h3><img src="../charts/png/05a_youth_posts.png" alt="青年见习岗位"><p class="muted">岗位数，不等于实际见习人数。</p></div>
<div class="panel"><h3>青年就业见习人数（万人）</h3><img src="../charts/png/05b_youth_participants.png" alt="青年见习人数"><p class="muted">人数，不等于岗位数；另有安徽“人次”口径单独保留。</p></div>
</div>
<p class="muted">青年见习岗位、人数、人次分别记录，均为 C 级地方专题指标，不相加、不排名。高校毕业生帮扶数据另以“实名登记离校未就业毕业生”口径保留；登记未就业毕业生帮扶率不是全体高校毕业生就业率。</p>
</section>

<section id="rights">
<h2>四、劳动权益保障专题</h2>
<div class="grid2">
<div class="panel"><h3>调解成功率与仲裁结案率（%）</h3><img src="../charts/png/04_labor_rights_rates.png" alt="劳动权益处理率"></div>
<div class="panel"><h3>解释边界</h3><p>调解成功率、仲裁结案率只反映流程处理结果，不代表劳动权益保障总体水平；案件数增加可能反映争议增加，也可能反映维权渠道更畅通。</p><p class="muted">劳动争议案件合计、仲裁立案、调解案件、劳动保障监察案件、欠薪线索、追发金额必须分开。广东 95.96 万件为调解+仲裁合计，江苏仲裁立案 12.26 万件与调解组织调处 33.2 万件分列，不能直接比较。</p></div>
</div>
</section>

<section id="data">
<h2>五、数据质量与来源说明</h2>
<div class="grid3">
<div class="panel"><h3>比较资格与核验状态（两个维度）</h3><img src="../charts/png/06_data_quality.png" alt="A/B/C"></div>
<div class="panel"><h3>各年份观察数量</h3><img src="../charts/png/07_year_coverage.png" alt="年份覆盖"></div>
<div class="panel"><h3>来源与证据</h3><p>正式观察实际引用 {n_sources} 个来源；来源目录登记 36 条。每条正式观察保留来源名称、网址、原文摘录、来源页/位置、提取方式和 A/B/C 理由。</p><p class="muted">行级审计：<a href="../../data/processed/observation_comparability_audit.csv">observation_comparability_audit.csv</a>；来源目录：<a href="../../docs/source_catalog.csv">source_catalog.csv</a>；PDF 报告：<a href="../../reports/final_report.pdf">final_report.pdf</a>。</p></div>
</div>
<div class="note">2023—2024 连续面板尚未建立：2023 年只有浙江 12 条历史观察，2025 年只有浙江 2 条待二次核验观察；跨年连续性审计全部为 trend_use_approved=false。不得把不同年度可视作连续趋势。</div>
</section>

<section id="filter">
<h2>六、省级观察筛选</h2>
<div class="panel">
<div class="filters">
<label>省份<select id="fProvince"><option value="">全部省份</option></select></label>
<label>年份<select id="fYear"><option value="">全部年份</option></select></label>
<label>指标<select id="fMetric"><option value="">全部指标</option></select></label>
<label>比较级别<select id="fLevel"><option value="">全部</option><option value="A">A</option><option value="B">B</option><option value="C">C</option></select></label>
<button onclick="resetFilters()" style="padding:8px 14px;border:1px solid #ccd3dc;border-radius:5px;background:#fff;cursor:pointer">清空筛选</button>
</div>
<p class="muted" id="filterSummary"></p>
<div class="table-wrap"><table><thead><tr><th>省份</th><th>年份</th><th>指标</th><th>标准值</th><th>单位</th><th>比较级别</th><th>来源ID</th></tr></thead><tbody id="rows"></tbody></table></div>
</div>
</section>

<footer>
<p>本看板为本地作品集交付物；所有图表和统计值由项目正式数据层生成。研究边界：31 省框架、21 省 2024 观察、19 省城镇新增就业 A/B 主比较；不支持全国排名或因果结论。</p>
<p>更多文档：<a href="../../reports/final_report.pdf">PDF 研究报告</a> · <a href="../../README.md">项目 README</a> · <a href="../../docs/source_catalog.md">来源目录</a> · <a href="../../docs/project_progress.md">项目进度</a></p>
</footer>
</main>
<script>
const DATA = {json.dumps(data, ensure_ascii=False)};
const provinceSel=document.getElementById('fProvince'), yearSel=document.getElementById('fYear'), metricSel=document.getElementById('fMetric'), levelSel=document.getElementById('fLevel'), tbody=document.getElementById('rows'), summary=document.getElementById('filterSummary');
function option(sel, values, label){{\n values.forEach(v=>{{const o=document.createElement('option');o.value=v;o.textContent=v;sel.appendChild(o);}});\n}}
option(provinceSel, DATA.provinceOptions); option(yearSel, DATA.yearOptions); option(metricSel, DATA.metricOptions);
function render(){{\n const p=provinceSel.value,y=yearSel.value,m=metricSel.value,l=levelSel.value;\n const rows=DATA.rows.filter(r=>(!p||r.region===p)&&(!y||String(r.year)===y)&&(!m||r.metric===m)&&(!l||r.level===l));\n summary.textContent=`当前显示 ${{rows.length}} / ${{DATA.rows.length}} 条正式观察；筛选仅作用于观察明细表，不重新计算上方图表。`;\n tbody.innerHTML=rows.map(r=>`<tr><td>${{r.region}}</td><td>${{r.year}}</td><td>${{r.metric}}</td><td>${{r.value===null?'—':r.value}}</td><td>${{r.unit}}</td><td><span class="badge ${{r.level}}">${{r.level}}</span></td><td>${{r.source}}</td></tr>`).join('');\n}}\n[provinceSel,yearSel,metricSel,levelSel].forEach(el=>el.addEventListener('change',render)); render();\nfunction resetFilters(){{provinceSel.value='';yearSel.value='';metricSel.value='';levelSel.value='';render();}}
</script>
</body>
</html>
"""
(OUT / "index.html").write_text(html, encoding="utf-8")
print("wrote", OUT / "index.html", "rows", len(rows), "provinces", n_prov, "main", n_main)
