"""生成31省覆盖矩阵与每省研究档案目录（仅基于当前真实状态）。"""

import csv
from pathlib import Path
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
obs = pd.read_csv(ROOT / "data" / "raw" / "official_observations.csv", encoding="utf-8-sig")
provinces = pd.read_csv(ROOT / "data" / "reference" / "provinces.csv", encoding="utf-8-sig")
inv = pd.read_csv(ROOT / "data" / "reference" / "previous_research_inventory.csv", encoding="utf-8-sig")

HR = {"辽宁", "江苏", "安徽", "湖北", "山东", "四川", "广东", "浙江", "黑龙江", "吉林", "重庆", "新疆"}
STATS = {"北京", "上海", "浙江", "山东", "湖北", "福建", "湖南"}
PRELIM = set()
YOUTH = {"辽宁", "江苏", "安徽", "上海", "山东", "四川", "浙江", "黑龙江", "重庆"}
RIGHTS = {"辽宁", "江苏", "安徽", "湖北", "山东", "四川", "广东", "浙江", "吉林", "新疆"}
TRAINING = {"上海", "辽宁", "江苏", "安徽", "湖北", "山东", "四川", "广东", "浙江", "黑龙江", "吉林", "重庆", "新疆"}

rows = []
for _, p in provinces.iterrows():
    prov = p["province"]
    sub = obs[obs["region"] == prov]
    metrics = sorted(set(sub["metric_code"]))
    sources = sorted(set(sub["source_id"]))
    status = "未开始"
    note = ""
    if len(metrics) > 0:
        status = "已完成初步核验"
        note = "2024年正式层指标已录入；仍缺2024以外历史数据和多源专题资料"
    elif prov in PRELIM:
        status = "已有前期线索，待核验"
        note = "前期会话提供初步数字；尚未从官方原文重新核验，未进入正式层"
    rows.append({
        "province": prov,
        "admin_type": p["admin_type"],
        "has_2024_hr_bulletin": "是" if prov in HR else ("部分（主要指标快报）" if prov == "天津" else "否"),
        "has_2024_stats_bulletin": "是" if prov in STATS else "否",
        "has_employment_report": "否",
        "has_youth": "是" if prov in YOUTH else "否",
        "has_labor_market": "否",
        "has_labor_rights": "是" if prov in RIGHTS else "否",
        "has_training": "是" if prov in TRAINING else "否",
        "has_history_formal": "否",
        "verified_metrics_count": len(metrics),
        "official_sources_count": len(sources),
        "local_topic_done": "初稿" if prov in HR or prov in STATS else "未开始",
        "data_gap": "正式层无2024指标" if len(metrics) == 0 else "历史/专题指标不完整",
        "research_status": status,
        "note": note,
    })

out = ROOT / "reports" / "province_research_coverage.csv"
with out.open("w", encoding="utf-8-sig", newline="") as f:
    w = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
    w.writeheader()
    w.writerows(rows)

# 每省独立研究档案
base = ROOT / "data" / "province_research"
base.mkdir(parents=True, exist_ok=True)
metric_names = {
    "new_urban_employment": "城镇新增就业", "reemployed_unemployed": "失业人员再就业",
    "difficult_persons_employment": "就业困难人员就业", "urban_survey_unemployment_rate": "城镇调查失业率",
    "subsidized_vocational_training": "补贴性职业技能培训", "mediation_success_rate": "调解成功率",
    "arbitration_case_closure_rate": "仲裁结案率", "recovered_wages": "追发工资等待遇",
    "labor_inspection_cases": "劳动保障监察案件", "labor_dispute_cases_total": "劳动争议案件合计",
    "year_end_resident_population": "年末常住人口", "public_employment_service_windows": "公共就业服务窗口",
    "employment_stations": "就业驿站", "zero_market": "零工市场", "job_fairs": "综合性招聘会",
    "job_vacancies_posted": "发布对接岗位需求", "youth_internship_posts": "青年见习岗位",
    "youth_internship_participants": "青年见习人数", "youth_internship_visits": "青年见习人次",
    "graduate_help_rate": "高校毕业生帮扶就业率", "graduated_2024_helped": "毕业生帮扶就业",
    "graduated_2024_registered_unemployed": "毕业生实名登记未就业", "long_term_unemployed_youth_helped": "长期失业青年帮扶",
    "signed_labor_contracts_retroactive": "督促补签劳动合同", "public_welfare_jobs": "城乡公益性岗位",
    "public_welfare_jobs_placed": "公益性岗位上岗", "unpaid_wages_cases": "查处欠薪案件",
    "wage_arrears_platform_clues": "欠薪平台线索", "workers_paid_wages": "追发工资涉及劳动者",
    "labor_dispute_workers_involved": "争议涉及劳动者", "arbitration_filing_cases": "仲裁立案",
    "arbitration_cases_closed": "仲裁审结", "workers_involved": "争议涉及劳动者",
    "public_employment_service_orgs": "公共就业服务机构", "public_employment_service_windows": "公共就业服务窗口",
    "employment_service_visits": "就业服务人次", "registered_recruitment_persons": "登记招聘人次",
    "workers_paid_wages": "追发工资涉及劳动者", "labor_dispute_workers_involved": "劳动争议涉及劳动者",
    "hotline_12333_calls": "12333热线接听量", "employment_service_visits": "就业服务人次",
}
for _, row in pd.DataFrame(rows).iterrows():
    prov = row["province"]
    sub = obs[obs["region"] == prov]
    d = base / prov
    d.mkdir(exist_ok=True)
    lines = [
        f"# {prov} 研究档案", "",
        f"- 行政层级：{row['admin_type']}",
        f"- 当前研究状态：{row['research_status']}",
        f"- 2024 年正式层指标数：{row['verified_metrics_count']}",
        f"- 官方来源数：{row['official_sources_count']}",
        f"- 2024 人社公报：{row['has_2024_hr_bulletin']}；2024 统计公报：{row['has_2024_stats_bulletin']}",
        f"- 青年就业资料：{row['has_youth']}；劳动权益资料：{row['has_labor_rights']}；技能培训资料：{row['has_training']}",
        f"- 历史数据（正式层）：{row['has_history_formal']}",
        f"- 数据缺口：{row['data_gap']}",
        f"- 备注：{row['note'] or '—'}", "",
        "## 已进入正式层的指标", "",
    ]
    if len(sub):
        for _, r in sub.iterrows():
            lines.append(f"- {metric_names.get(r['metric_code'], r['metric_code'])}：{r['standard_value']} {r['standard_unit']}（{r['source_id']}）")
    else:
        lines.append("- 暂无")
    lines += ["", "## 官方来源（已核验）", ""]
    for _, r in sub.drop_duplicates("source_id").iterrows():
        lines.append(f"- [{r['source_title']}]({r['source_url']})")
    if not len(sub):
        lines.append("- 暂无已核验来源")
    lines += ["", "## 待做", "",
              "- 按 `data/reference/province_portals.csv` 检索 2024 年官方统计公报/人社公报/就业专项报告",
              "- 逐条摘录原文、页码/位置、统计对象、统计范围、单位与口径",
              "- 通过口径审计后再写入正式层；无原文不得进入正式层", ""]
    (d / "research_notes.md").write_text("\n".join(lines), encoding="utf-8")

print("wrote", out, "rows", len(rows), "province dirs", len(list(base.iterdir())))
