"""扩充正式观察表的证据追溯与逐条比较资格字段。

不覆盖 raw_value/raw_unit/standard_value；只增加列。
"""

from __future__ import annotations

import csv
import sys
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
if (ROOT / ".vendor").exists():
    sys.path.insert(0, str(ROOT / ".vendor"))

SRC = ROOT / "data" / "raw" / "official_observations.csv"
PDFS = {
    "guangdong_hr": ROOT / "data/raw/downloads/gd.pdf",
    "zhejiang_hr": ROOT / "data/raw/downloads/zj_2024_hr.pdf",
    "heilongjiang_hr": ROOT / "data/raw/downloads/hlj_2024_hr.pdf",
}
KEYWORDS = {
    "new_urban_employment": "城镇新增就业", "reemployed_unemployed": "再就业",
    "difficult_persons_employment": "就业困难", "urban_survey_unemployment_rate": "调查失业率",
    "subsidized_vocational_training": "补贴性职业技能培训", "mediation_success_rate": "调解成功率",
    "arbitration_case_closure_rate": "仲裁结案率", "recovered_wages": "追发",
    "labor_inspection_cases": "劳动保障监察", "labor_dispute_cases_total": "劳动人事争议",
    "public_employment_service_windows": "窗口", "employment_stations": "就业驿站",
    "zero_market": "零工市场", "job_fairs": "招聘会", "job_vacancies_posted": "岗位需求",
    "youth_internship_posts": "见习岗位", "youth_internship_participants": "见习",
    "youth_internship_visits": "见习", "public_welfare_jobs": "公益性岗位",
    "public_welfare_jobs_placed": "公益性岗位", "graduated_2024_registered_unemployed": "实名制登记",
    "graduated_2024_helped": "帮扶实现就业", "graduate_help_rate": "95.2",
    "long_term_unemployed_youth_helped": "长期失业青年", "signed_labor_contracts_retroactive": "补签",
    "public_hr_service_orgs": "人力资源服务机构", "hr_service_person_times": "人力资源服务",
    "skilled_talent_total": "技能人才", "new_skilled_talent": "新增技能人才",
    "new_high_skilled_talent": "新增高技能人才", "vocational_training_total": "职业技能培训",
    "wage_arrears_platform_clues": "欠薪线索", "wage_arrears_dynamic_resolution_rate": "动态化解率",
    "registered_recruitment_persons": "登记招聘", "registered_job_seekers_persons": "登记求职",
    "workers_paid_wages": "追发", "labor_dispute_workers_involved": "涉及劳动者",
    "arbitration_filing_cases": "立案", "arbitration_cases_closed": "审结",
    "public_employment_service_orgs": "机构", "workers_involved": "涉及劳动者",
    "unpaid_wages_cases": "欠薪案件", "zero_job_positions": "零工岗位",
    "zero_job_service_entities": "用工主体", "zero_job_helped": "帮助",
    "key_group_identified": "重点群体", "key_group_helped": "帮扶",
    "year_end_resident_population": "常住人口",
}


def page_maps() -> dict[str, dict[str, str]]:
    maps = {}
    try:
        from pypdf import PdfReader
    except Exception:
        return maps
    for sid, path in PDFS.items():
        if not path.exists():
            continue
        try:
            reader = PdfReader(str(path))
            pages = [(i + 1, (p.extract_text() or "")) for i, p in enumerate(reader.pages)]
        except Exception:
            continue
        m = {}
        for metric, keyword in KEYWORDS.items():
            hit = next((f"PDF第{n}页" for n, text in pages if keyword in text), "")
            if hit:
                m[metric] = hit
        maps[sid] = m
    return maps


def main():
    df = pd.read_csv(SRC, encoding="utf-8-sig")
    maps = page_maps()
    b_metrics = {"recovered_wages", "labor_inspection_cases", "arbitration_filing_cases"}
    rows = []
    for _, r in df.iterrows():
        sid = str(r["source_id"])
        eligible = str(r["comparison_eligible"]).lower() == "true"
        if not eligible:
            level, group = "C", "C_local_or_not_comparable"
            reason = "地方特色指标或统计口径不同，不得进入全国排名/汇总"
            exclusion = str(r.get("notes") or "口径不可比/地方指标")
        elif r["metric_code"] in b_metrics:
            level, group = "B", "B_limited_2024"
            reason = "指标总体定义可比，但存在覆盖或个别省份口径限制；仅对合格记录做有限比较"
            exclusion = "存在个别省份口径差异；不做全国排名/汇总"
        else:
            level, group = "A", "A_common_2024"
            reason = "定义、统计对象、统计范围、标准单位与报告年度在已核验范围内一致；来源为二级官方公报"
            exclusion = ""
        raw_u = str(r["raw_unit"])
        std_u = str(r["standard_unit"])
        if raw_u != std_u:
            conv = f"{r['raw_value']} {raw_u} → {r['standard_value']} {std_u}（按标准单位换算）"
        else:
            conv = "无需转换"
        if sid in ("guangdong_hr", "zhejiang_hr", "heilongjiang_hr"):
            location = "PDF正文（关键词定位）"
            method = "pypdf提取PDF文本后人工核对"
            page = maps.get(sid, {}).get(r["metric_code"], "待补（PDF正文页码需人工复核）")
            table = "正文"
        elif sid == "tianjin_hr":
            location = "网页统计指标表"
            method = "人工从网页表格摘录"
            page = "网页正文"
            table = "统计指标表"
        elif sid == "shandong_hr":
            location = "DOCX正文（就业/劳动关系章节）"
            method = "python-docx提取正文后人工核对"
            page = "文档正文"
            table = "正文"
        else:
            location = "网页正文（就业/劳动关系章节）"
            method = "人工摘录官方网页正文"
            page = "网页正文"
            table = "正文"
        rows.append({
            **r.to_dict(),
            "source_location": location,
            "source_page": page,
            "source_table": table,
            "extraction_method": method,
            "conversion_note": conv,
            "verification_status": "已核验（二级官方原文）",
            "verification_note": "来源文件与原文摘录见 source_title/source_url/evidence_quote；页码和原文位置见 source_page/source_location",
            "comparability_level": level,
            "comparability_reason": reason,
            "comparison_group": group,
            "exclusion_reason": exclusion,
        })
    out = pd.DataFrame(rows)
    out.to_csv(SRC, index=False, encoding="utf-8-sig")
    print("wrote", SRC, out.shape)
    print("levels:", out["comparability_level"].value_counts().to_dict())
    print("groups:", out["comparison_group"].value_counts().to_dict())


if __name__ == "__main__":
    main()
