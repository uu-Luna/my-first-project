"""生成指标字典质量审计与指标级比较准入规则。"""

import pandas as pd
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
obs = pd.read_csv(ROOT / "data/raw/official_observations.csv", encoding="utf-8-sig")
md = pd.read_csv(ROOT / "data/reference/metric_dictionary.csv", encoding="utf-8-sig")

# 1) 字典质量审计
rows = []
for _, r in md.iterrows():
    definition = str(r.get("definition", "") or "")
    obj = str(r.get("statistical_object", "") or "")
    scope = str(r.get("statistical_scope", "") or "")
    period = str(r.get("statistical_period", "") or "")
    numerator = str(r.get("numerator", "") or "")
    denominator = str(r.get("denominator", "") or "")
    issues = []
    if "待核验" in definition or definition.strip() == "":
        issues.append("定义待核验")
    if "待核验" in obj or obj.strip() == "":
        issues.append("统计对象待核验")
    if "待核验" in scope or scope.strip() == "":
        issues.append("统计范围待核验")
    if "待核验" in period or period.strip() == "":
        issues.append("统计周期待核验")
    if not numerator or not denominator:
        issues.append("分子/分母未填写或待核验")
    rows.append({
        "metric_code": r["metric_code"], "metric_name": r["metric_name"],
        "definition_status": "待核验" if "定义待核验" in issues else "已填",
        "object_status": "待核验" if "统计对象待核验" in issues else "已填",
        "scope_status": "待核验" if "统计范围待核验" in issues else "已填",
        "period_status": "待核验" if "统计周期待核验" in issues else "已填",
        "numerator_denominator_status": "待核验" if "分子/分母未填写或待核验" in issues else "已填",
        "audit_result": "待补定义" if issues else "通过",
        "issue_type": "；".join(issues) if issues else "",
        "correction_note": "保留待核验，不根据指标名称自行推测定义" if issues else "已保留官方/来源口径与限制",
        "auditor_date": "2026-12-17",
    })
audit = pd.DataFrame(rows)
audit.to_csv(ROOT / "data/processed/metric_dictionary_audit.csv", index=False, encoding="utf-8-sig")

# 2) 指标级比较准入
groups = obs.groupby("metric_code")
rules = []
for code, g in groups:
    lv = g["comparability_level"].value_counts().to_dict()
    n = g["region"].nunique()
    a = int(lv.get("A", 0)); b = int(lv.get("B", 0)); c = int(lv.get("C", 0))
    meta = md[md["metric_code"] == code]
    name = meta.iloc[0]["metric_name"] if len(meta) else code
    rules.append({
        "metric_code": code, "metric_name": name, "n_regions": n,
        "coverage_pct_of_31": round(n / 31 * 100, 1),
        "A_records": a, "B_records": b, "C_records": c,
        "descriptive_allowed": "是（仅已核验样本内）" if (a + b) > 0 else "否（仅地方专题）",
        "sample_ranking_allowed": "是（仅已核验样本内，不得称全国排名）" if a > 0 else "否",
        "correlation_allowed": "探索性（仅A级，n需报告）" if a >= 4 else "否",
        "standardization_allowed": "是（仅有人口分母的7省）" if code == "new_urban_employment" else "否（缺人口分母或指标不适用）",
        "required_denominators": "年末常住人口；16-59岁人口" if code == "new_urban_employment" else "待核验",
        "cannot_answer": "全国31省排名/均值；未覆盖省份；因果解释",
    })
pd.DataFrame(rules).sort_values("metric_code").to_csv(ROOT / "data/processed/metric_comparability_rules.csv", index=False, encoding="utf-8-sig")
print("dictionary audit:", audit["audit_result"].value_counts().to_dict(), "rows", len(audit))
print("metric rules rows", len(rules))
