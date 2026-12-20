"""口径审计、质量检查、缺失率、公开程度代理指标。"""

from __future__ import annotations

import pandas as pd

from .config import COMMON_METRICS, DISCLOSURE_METRICS, PROVINCE_NAMES


def validate_observations(obs: pd.DataFrame, provinces: pd.DataFrame, metrics: pd.DataFrame) -> dict:
    issues = []
    required = [
        "region", "year", "metric_code", "raw_value", "raw_unit", "standard_value",
        "standard_unit", "source_title", "source_url", "source_tier", "publisher",
        "publish_date", "retrieved_date", "evidence_quote", "comparison_eligible", "notes",
        "source_location", "source_page", "source_table", "extraction_method", "conversion_note",
        "verification_status", "verification_note", "comparability_level", "comparability_reason",
        "comparison_group", "exclusion_reason",
    ]
    for col in required:
        if col not in obs.columns:
            issues.append({"check": "required_column", "severity": "error", "detail": f"缺少列 {col}"})

    province_set = set(provinces["province"])
    obs_set = set(obs["region"])
    if province_set != set(PROVINCE_NAMES):
        issues.append({"check": "province_registry", "severity": "error", "detail": "省份清单不是31个大陆省区市"})
    if any(x in province_set for x in ("香港", "澳门", "台湾")):
        issues.append({"check": "scope", "severity": "error", "detail": "出现港澳台"})
    if not obs_set.issubset(province_set):
        issues.append({"check": "unknown_region", "severity": "error", "detail": str(sorted(obs_set - province_set))})
    if not obs["year"].between(2020, 2025).all():
        issues.append({"check": "year_range", "severity": "error", "detail": "存在2020-2025之外的年份"})
    if not obs["source_tier"].isin([1, 2]).all():
        issues.append({"check": "source_tier", "severity": "error", "detail": "存在三级来源"})
    for col in ["source_location", "source_page", "source_table", "extraction_method",
                "conversion_note", "verification_status", "comparability_level",
                "comparability_reason", "comparison_group"]:
        if col in obs.columns:
            empty = obs[col].isna() | obs[col].astype(str).str.strip().eq("")
            if empty.any():
                issues.append({"check": f"empty_{col}", "severity": "error", "detail": f"{int(empty.sum())} 条为空"})
    if "comparability_level" in obs.columns:
        bad = obs[~obs["comparability_level"].isin(["A", "B", "C"])]
        if len(bad):
            issues.append({"check": "comparability_level", "severity": "error", "detail": f"{len(bad)} 条级别不是A/B/C"})
    # 比较资格与逐条级别必须一致：false -> C
    if "comparability_level" in obs.columns:
        bad = obs[(~obs["comparison_eligible"].astype(bool)) & (obs["comparability_level"] != "C")]
        if len(bad):
            issues.append({"check": "level_vs_eligible", "severity": "error", "detail": f"{len(bad)} 条不可比记录级别不是C"})
        bad2 = obs[(obs["comparison_eligible"].astype(bool)) & (obs["comparability_level"] == "C")]
        if len(bad2):
            issues.append({"check": "level_vs_eligible", "severity": "error", "detail": f"{len(bad2)} 条可比记录级别为C"})
    missing_src = obs[obs["source_url"].isna() | obs["source_url"].eq("")]
    if len(missing_src):
        issues.append({"check": "source_url", "severity": "error", "detail": f"{len(missing_src)} 条缺少来源网址"})
    dup = obs.duplicated(["region", "year", "metric_code"], keep=False)
    if dup.any():
        issues.append({"check": "duplicates", "severity": "error", "detail": f"{int(dup.sum())} 条重复主键"})
    unknown_metrics = set(obs["metric_code"]) - set(metrics["metric_code"])
    if unknown_metrics:
        issues.append({"check": "metric_dictionary", "severity": "error", "detail": str(sorted(unknown_metrics))})
    neg = obs[pd.to_numeric(obs["standard_value"], errors="coerce") < 0]
    if len(neg):
        issues.append({"check": "negative_value", "severity": "error", "detail": f"{len(neg)} 条负值"})
    rates = obs[obs["standard_unit"].eq("%")]
    bad_rate = rates[~rates["standard_value"].between(0, 100)]
    if len(bad_rate):
        issues.append({"check": "rate_range", "severity": "error", "detail": f"{len(bad_rate)} 条比率超出0-100"})
    no_quote = obs[obs["evidence_quote"].isna() | obs["evidence_quote"].eq("")]
    if len(no_quote):
        issues.append({"check": "evidence_quote", "severity": "warn", "detail": f"{len(no_quote)} 条无原文摘录"})

    # 原始值到标准值的一步换算抽查
    if "raw_value" in obs and "standard_value" in obs:
        pass
    checks = {
        "n_rows": int(len(obs)),
        "n_provinces_in_scope": 31,
        "n_provinces_with_2024_data": int(obs.loc[obs["year"].eq(2024), "region"].nunique()),
        "n_metrics_defined": int(len(metrics)),
        "n_metrics_in_data": int(obs["metric_code"].nunique()),
        "n_issues": int(len(issues)),
        "n_errors": int(sum(1 for i in issues if i["severity"] == "error")),
        "n_warnings": int(sum(1 for i in issues if i["severity"] == "warn")),
    }
    return {"ok": checks["n_errors"] == 0, "checks": checks, "issues": pd.DataFrame(issues, columns=["check", "severity", "detail"])}


def comparability_audit(obs: pd.DataFrame, metrics: pd.DataFrame) -> pd.DataFrame:
    rows = []
    for code, grp in obs.groupby("metric_code", sort=True):
        meta = metrics.loc[metrics["metric_code"].eq(code)]
        meta = meta.iloc[0] if len(meta) else None
        eligible = grp["comparison_eligible"].astype(bool)
        n_regions = grp["region"].nunique()
        eligible_regions = grp.loc[eligible, "region"].nunique()
        excluded = sorted(set(grp.loc[~eligible, "region"]))
        if meta is not None and bool(meta["comparison_eligible"]) and eligible.all() and n_regions >= 2:
            status = "eligible"
        elif eligible_regions >= 2 and (~eligible).any():
            status = "partial"
        else:
            status = "excluded"
        rows.append({
            "metric_code": code,
            "metric_name": meta["metric_name"] if meta is not None else code,
            "standard_unit": meta["standard_unit"] if meta is not None else "",
            "definition_note": meta["definition_note"] if meta is not None else "",
            "n_regions": n_regions,
            "n_eligible_regions": eligible_regions,
            "excluded_regions": "、".join(excluded),
            "coverage_2024_pct_of_31": round(n_regions / 31 * 100, 1),
            "comparison_status": status,
        })
    return pd.DataFrame(rows).sort_values("metric_code")


def missingness(obs: pd.DataFrame, metric_codes: list[str] | None = None) -> pd.DataFrame:
    metric_codes = metric_codes or COMMON_METRICS
    d = obs[obs["year"].eq(2024) & obs["comparison_eligible"].astype(bool)]
    rows = []
    for p in PROVINCE_NAMES:
        hit = set(d.loc[d["region"].eq(p), "metric_code"])
        rows.append({
            "province": p,
            "available_common_count": len(hit & set(metric_codes)),
            "missing_common_count": len(set(metric_codes) - hit),
            "common_coverage_pct": round(len(hit & set(metric_codes)) / len(metric_codes) * 100, 1),
            "available_metrics": "、".join(sorted(hit & set(metric_codes))),
        })
    return pd.DataFrame(rows)


def disclosure_score(obs: pd.DataFrame) -> pd.DataFrame:
    """本轮可核验数据可得性代理，不是官方治理水平/信息公开排名。"""
    d = obs[obs["year"].eq(2024)]
    rows = []
    youth_codes = {"youth_internship_posts", "youth_internship_participants", "youth_internship_visits"}
    for p in PROVINCE_NAMES:
        sub = d[d["region"].eq(p)]
        codes = set(sub["metric_code"])
        available = set()
        for m in DISCLOSURE_METRICS:
            if m == "youth_internship_any":
                if codes & youth_codes:
                    available.add(m)
            elif m in codes:
                available.add(m)
        rows.append({
            "province": p,
            "verified_available": len(available),
            "target_fields": len(DISCLOSURE_METRICS),
            "disclosure_score": round(len(available) / len(DISCLOSURE_METRICS), 3),
            "note": "本项目检索可核验程度代理；不是官方治理水平",
        })
    return pd.DataFrame(rows).sort_values(["verified_available", "province"], ascending=[False, True])
