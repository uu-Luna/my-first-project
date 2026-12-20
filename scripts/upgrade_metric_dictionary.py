"""扩展指标字典到研究级字段，不改变已有指标代码与数值。"""

import csv
from pathlib import Path
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
src = ROOT / "data" / "reference" / "metric_dictionary.csv"
df = pd.read_csv(src, encoding="utf-8-sig")

A = {
    "new_urban_employment", "reemployed_unemployed", "difficult_persons_employment",
    "urban_survey_unemployment_rate", "subsidized_vocational_training",
    "mediation_success_rate", "arbitration_case_closure_rate",
}
B = {"recovered_wages", "labor_inspection_cases", "arbitration_filing_cases"}

# 逐指标补充官方可确认或明确待核验的内容
M = {
    "new_urban_employment": {
        "original_metric_names": "城镇新增就业人数；城镇新增就业",
        "definition": "报告期内本地区城镇累计新就业人员数与自然减员人数之差（天津官方指标解释）；其他省份具体年度口径待逐条核验",
        "statistical_object": "城镇就业人员", "statistical_scope": "行政辖区内城镇", "statistical_period": "年度累计",
        "numerator": "城镇累计新就业人员数 - 自然减员人数", "denominator": "—",
        "known_limitations": "不能解释为净增岗位或入职人数；受统计制度、自然减员口径影响；天津为快报数",
    },
    "reemployed_unemployed": {
        "original_metric_names": "城镇失业人员再就业人数；失业人员实现再就业；城镇失业人员就业",
        "definition": "报告期内城镇失业人员实现再就业的人数；部分省使用“失业人员就业/再就业”近似表述，需逐条核验",
        "statistical_object": "城镇失业人员", "statistical_scope": "行政辖区内", "statistical_period": "年度累计",
        "numerator": "报告期内城镇失业人员实现再就业人数", "denominator": "—",
        "known_limitations": "2024/2025年南京表述不同；不能与新增就业重复相加",
    },
    "difficult_persons_employment": {
        "original_metric_names": "就业困难人员就业人数；就业困难人员实现就业；帮扶就业困难人员就业",
        "definition": "报告期内就业困难人员实现就业的人数",
        "statistical_object": "就业困难人员", "statistical_scope": "行政辖区内", "statistical_period": "年度累计",
        "numerator": "报告期内就业困难人员实现就业人数", "denominator": "—",
        "known_limitations": "上海原文为“帮助就业困难人员实现就业76677人”，已换算为万人",
    },
    "urban_survey_unemployment_rate": {
        "original_metric_names": "城镇调查失业率平均值；城镇调查失业率",
        "definition": "城镇调查失业率平均值；抽样调查口径，不是城镇登记失业率",
        "statistical_object": "城镇常住人口中的劳动力调查样本", "statistical_scope": "省级调查样本", "statistical_period": "年度平均",
        "numerator": "调查失业人数", "denominator": "调查劳动力人数",
        "known_limitations": "不能与城镇登记失业率混用；不能用于地方个案推断",
    },
    "registered_unemployment_rate": {
        "original_metric_names": "城镇登记失业率",
        "definition": "城镇登记失业人员数占城镇从业人员与登记失业人员数之和的比例（待核验具体制度定义）",
        "statistical_object": "城镇登记失业人员", "statistical_scope": "登记口径", "statistical_period": "年末/年度平均（待核验）",
        "numerator": "城镇登记失业人员数", "denominator": "城镇从业人员数+城镇登记失业人员数",
        "known_limitations": "不是城镇调查失业率；项目未将其作为正式比较指标",
    },
    "subsidized_vocational_training": {
        "original_metric_names": "补贴性职业技能培训；补贴性职业技能培训人次；政府补贴类培训",
        "definition": "政府补贴性职业技能培训人次；各省是否含创业培训等需核验",
        "statistical_object": "参加补贴性职业技能培训人员", "statistical_scope": "行政辖区内", "statistical_period": "年度累计",
        "numerator": "补贴性职业技能培训人次", "denominator": "—",
        "known_limitations": "人次不是人数；不同省培训项目范围可能不同；不能与一般职业技能培训混用",
    },
    "vocational_training_total": {
        "original_metric_names": "职业技能培训；职业技能培训人次；开展职业技能培训",
        "definition": "一般/全口径职业技能培训人次（具体项目范围待核验）",
        "statistical_object": "参加职业技能培训人员", "statistical_scope": "行政辖区内", "statistical_period": "年度累计",
        "numerator": "职业技能培训人次", "denominator": "—",
        "known_limitations": "不等于补贴性培训；浙江174万人次为全口径表述",
    },
    "mediation_success_rate": {
        "original_metric_names": "劳动人事争议调解成功率；劳动争议调解成功率；调解成功率",
        "definition": "劳动人事争议调解成功率；具体分子分母口径待逐省核验",
        "statistical_object": "劳动人事争议调解案件/组织", "statistical_scope": "调解组织及仲裁调解", "statistical_period": "年度累计",
        "numerator": "调解组织达成调解协议及和解案件数+仲裁调解结案数（待核验）", "denominator": "调解组织结案数+仲裁机构结案数（待核验）",
        "known_limitations": "不同省调解组织范围、结案口径可能不同；仅流程结果，不代表权益保障总体水平",
    },
    "arbitration_case_closure_rate": {
        "original_metric_names": "劳动人事争议仲裁结案率；仲裁结案率",
        "definition": "当期审结案件数/(上期末累计未结争议案件数+当期立案受理案件数)×100%（黑龙江公报指标解释可作参考）",
        "statistical_object": "劳动人事争议仲裁案件", "statistical_scope": "各级劳动人事争议仲裁委员会", "statistical_period": "年度累计",
        "numerator": "当期审结案件数", "denominator": "上期末累计未结争议案件数+当期立案受理案件数",
        "known_limitations": "仅结案效率；案件量与结案率不能直接等同权益保障水平",
    },
    "labor_dispute_cases_total": {
        "original_metric_names": "劳动人事争议案件；调解组织和仲裁机构共办理案件；受理劳动人事争议案件",
        "definition": "部分省为调解组织+仲裁机构合计办理；部分省只含仲裁或另有口径，不能直接统一",
        "statistical_object": "劳动人事争议案件", "statistical_scope": "各地口径不一致", "statistical_period": "年度累计",
        "numerator": "—", "denominator": "—",
        "known_limitations": "禁止与仲裁单列案件或调解单列案件直接比较；广东95.96万件为调解+仲裁合计",
    },
    "arbitration_filing_cases": {
        "original_metric_names": "仲裁机构立案受理劳动人事争议案件；立案受理",
        "definition": "劳动人事争议仲裁机构立案受理案件数",
        "statistical_object": "劳动人事争议仲裁案件", "statistical_scope": "仲裁机构", "statistical_period": "年度累计",
        "numerator": "当期立案受理案件数", "denominator": "—",
        "known_limitations": "目前仅江苏、四川两省覆盖；不能与调解+仲裁合计口径比较",
    },
    "recovered_wages": {
        "original_metric_names": "追发工资等待遇金额；为劳动者追发工资等待遇；追讨工资等待遇",
        "definition": "劳动保障监察执法（或欠薪案件）追发工资等待遇金额",
        "statistical_object": "被追发工资待遇劳动者", "statistical_scope": "劳动保障监察/欠薪案件", "statistical_period": "年度累计",
        "numerator": "实际追发工资金额", "denominator": "—",
        "known_limitations": "不是欠薪总额；不是所有欠薪都通过执法追发；安徽为欠薪案件窄口径，已排除",
    },
    "labor_inspection_cases": {
        "original_metric_names": "查处劳动保障违法案件；劳动保障监察案件；举报投诉案件办结",
        "definition": "劳动保障监察查处违法案件数；部分省为举报投诉办结口径",
        "statistical_object": "劳动保障监察案件", "statistical_scope": "各级人社部门行政辖区", "statistical_period": "年度累计",
        "numerator": "查处/办结案件数", "denominator": "—",
        "known_limitations": "湖北为举报投诉办结口径，已排除；案件数受执法强度和公开习惯影响",
    },
    "public_employment_service_orgs": {
        "original_metric_names": "公共就业和人才服务机构；公共就业服务机构",
        "definition": "公共就业和人才服务机构数量（机构数）",
        "statistical_object": "公共就业和人才服务机构", "statistical_scope": "行政辖区", "statistical_period": "年末",
        "numerator": "—", "denominator": "—",
        "known_limitations": "与广东“窗口数”不可比；机构数不等于服务能力",
    },
    "public_employment_service_windows": {
        "original_metric_names": "公共就业和人才交流服务机构（窗口）",
        "definition": "公共就业和人才交流服务机构窗口数量",
        "statistical_object": "公共就业和人才交流服务机构窗口", "statistical_scope": "广东省", "statistical_period": "年末",
        "numerator": "—", "denominator": "—",
        "known_limitations": "窗口数不是机构数；不能与机构数比较",
    },
    "employment_stations": {
        "original_metric_names": "就业驿站；就业服务站点",
        "definition": "就业驿站数量（地方口径）",
        "statistical_object": "就业驿站", "statistical_scope": "广东省", "statistical_period": "年末",
        "numerator": "—", "denominator": "—",
        "known_limitations": "地方特色；各地站点定义不同",
    },
    "public_market_demand_persons": {
        "original_metric_names": "公共就业服务市场需求人数；市场需求人数",
        "definition": "公共就业服务机构市场供求重点调查中的市场需求人数",
        "statistical_object": "公共就业服务市场用人单位需求", "statistical_scope": "公共就业服务机构重点调查", "statistical_period": "年度/季度累计（待核验）",
        "numerator": "—", "denominator": "—",
        "known_limitations": "不能代表全社会劳动力市场；需核实是人数还是人次",
    },
    "public_market_job_seekers": {
        "original_metric_names": "公共就业服务市场登记求职人数；登记求职人数；求职人数",
        "definition": "公共就业服务机构市场供求重点调查中的登记求职人数",
        "statistical_object": "登记求职人员", "statistical_scope": "公共就业服务机构重点调查", "statistical_period": "年度/季度累计（待核验）",
        "numerator": "—", "denominator": "—",
        "known_limitations": "重点调查/登记口径，不代表全社会求职人数",
    },
    "job_to_seeker_ratio": {
        "original_metric_names": "求人倍率；岗位需求/求职人数",
        "definition": "求人倍率=公共就业服务市场需求人数÷登记求职人数；必须使用同一统计口径",
        "statistical_object": "公共就业服务市场供求", "statistical_scope": "公共就业服务机构重点调查", "statistical_period": "年度/季度（待核验）",
        "numerator": "市场需求人数", "denominator": "登记求职人数",
        "known_limitations": "不能解释为全社会岗位供求比例；分子分母必须同口径；项目暂未纳入正式数据",
    },
    "youth_internship_posts": {
        "original_metric_names": "青年就业见习岗位；就业见习岗位；高校毕业生就业见习岗位",
        "definition": "开发/提供的青年就业见习岗位数量",
        "statistical_object": "青年就业见习岗位", "statistical_scope": "各地口径", "statistical_period": "年度累计/年末",
        "numerator": "见习岗位数", "denominator": "—",
        "known_limitations": "岗位数不是见习人数；不能与人数/人次相加；年龄对象范围需逐省核实",
    },
    "youth_internship_participants": {
        "original_metric_names": "青年就业见习人数；就业见习人数；组织参加就业见习",
        "definition": "参加青年就业见习的人数",
        "statistical_object": "青年就业见习人员", "statistical_scope": "各地口径", "statistical_period": "年度累计",
        "numerator": "参加见习人数", "denominator": "—",
        "known_limitations": "不是见习岗位数；对象可能是高校毕业生等青年，年龄范围需逐省核实",
    },
    "youth_internship_visits": {
        "original_metric_names": "青年就业见习人次；安排青年见习人次",
        "definition": "青年就业见习人次（人次口径）",
        "statistical_object": "青年就业见习人员", "statistical_scope": "各地口径", "statistical_period": "年度累计",
        "numerator": "见习人次", "denominator": "—",
        "known_limitations": "人次不是人数；不能与岗位数相加",
    },
    "graduated_2024_registered_unemployed": {
        "original_metric_names": "实名登记离校未就业高校毕业生；2024届离校未就业高校毕业生实名登记",
        "definition": "实名登记的2024届离校未就业高校毕业生人数（登记未就业口径）",
        "statistical_object": "2024届离校未就业高校毕业生", "statistical_scope": "实名登记人员", "statistical_period": "年度累计",
        "numerator": "—", "denominator": "—",
        "known_limitations": "分母是登记未就业毕业生，不是全体高校毕业生；不能计算全体毕业生就业率",
    },
    "graduated_2024_helped": {
        "original_metric_names": "帮扶实现就业；高校毕业生帮扶就业；帮助实现就业创业",
        "definition": "经过帮扶实现就业创业的高校毕业生人数（具体帮扶口径待核验）",
        "statistical_object": "离校未就业高校毕业生", "statistical_scope": "实名登记/帮扶对象", "statistical_period": "年度累计",
        "numerator": "—", "denominator": "—",
        "known_limitations": "不能与登记未就业人数之外的群体混用；不能直接当全体毕业生就业人数",
    },
    "graduate_help_rate": {
        "original_metric_names": "高校毕业生帮扶就业率；帮扶就业创业占比",
        "definition": "帮扶实现就业人数÷实名登记离校未就业毕业生人数（以当地原文分母为准）",
        "statistical_object": "登记未就业高校毕业生", "statistical_scope": "实名登记", "statistical_period": "年度累计",
        "numerator": "帮扶实现就业创业人数", "denominator": "实名登记离校未就业毕业生人数",
        "known_limitations": "不是全体高校毕业生就业率；分母需逐省核实",
    },
    "unpaid_wages_cases": {
        "original_metric_names": "查处欠薪案件；确认欠薪案件；欠薪案件",
        "definition": "查处/确认欠薪案件数（具体是立案、查处还是结案待核验）",
        "statistical_object": "欠薪案件", "statistical_scope": "劳动保障监察/欠薪治理", "statistical_period": "年度累计",
        "numerator": "—", "denominator": "—",
        "known_limitations": "不能与欠薪线索数混同；线索≠确认案件；不能与仲裁案件混同",
    },
    "wage_arrears_platform_clues": {
        "original_metric_names": "全国欠薪线索平台线索；欠薪线索",
        "definition": "全国根治欠薪线索反映平台接收/处置的线索数",
        "statistical_object": "欠薪线索", "statistical_scope": "全国平台/地方接收", "statistical_period": "年度累计",
        "numerator": "—", "denominator": "—",
        "known_limitations": "线索不等于确认欠薪案件；不等于实际欠薪金额；原文单位万件/万条需保留",
    },
    "signed_labor_contracts_retroactive": {
        "original_metric_names": "督促补签劳动合同；补签劳动合同",
        "definition": "劳动保障监察督促用人单位与劳动者补签劳动合同人数",
        "statistical_object": "被督促补签劳动合同劳动者", "statistical_scope": "劳动保障监察", "statistical_period": "年度累计",
        "numerator": "—", "denominator": "—",
        "known_limitations": "地方专项执法结果；不等于全部未签合同人数",
    },
}

rows = []
for _, r in df.iterrows():
    code = r["metric_code"]
    extra = M.get(code, {})
    level = "A" if code in A else ("B" if code in B else "C")
    # 对已明确不参与全国比较的指标保持 C
    if code not in A and code not in B:
        level = "C"
    definition = extra.get("definition") or str(r.get("definition_note", "") or "待核验")
    rows.append({
        "metric_code": code,
        "metric_name": r["metric_name"],
        "original_metric_names": extra.get("original_metric_names", r["metric_name"]),
        "definition": definition,
        "statistical_object": extra.get("statistical_object", "待核验"),
        "statistical_scope": extra.get("statistical_scope", "待核验"),
        "statistical_period": extra.get("statistical_period", "年度累计（待核验）"),
        "standard_unit": r["standard_unit"],
        "raw_unit": "以 official_observations.csv 的 raw_unit 为准；可能为万人/人/万件/件等" if code in set(pd.read_csv(ROOT/"data/raw/official_observations.csv", encoding="utf-8-sig")["metric_code"]) else r["standard_unit"],
        "conversion_rule": "保留 raw_value/raw_unit；按标准单位换算；人→万人÷10000；件→万件÷10000；同单位不转换；见 conversion_note",
        "numerator": extra.get("numerator", "—"),
        "denominator": extra.get("denominator", "—"),
        "data_source_type": "省级统计公报/人社事业发展统计公报/官方网页（二级）",
        "comparability_level": level,
        "exclusion_conditions": "逐条见 observation_comparability_audit.csv；C级不得参与全国排名/汇总",
        "known_limitations": extra.get("known_limitations", str(r.get("definition_note", "") or "口径与覆盖范围待核验")),
        "comparison_eligible": r["comparison_eligible"],
        "definition_note": r["definition_note"],
    })

out = pd.DataFrame(rows)
out.to_csv(src, index=False, encoding="utf-8-sig")
print("wrote", src, "rows", len(out), "columns", len(out.columns))
print("levels:", out["comparability_level"].value_counts().to_dict())
