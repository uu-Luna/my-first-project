"""分析层：面板、标准化、缺失、相关性与地方专题输出。"""

from __future__ import annotations

import pandas as pd

from .config import COMMON_METRICS, PROVINCE_NAMES


def build_panel(obs: pd.DataFrame, provinces: pd.DataFrame, metrics: list[str] | None = None) -> pd.DataFrame:
    """2024 年 31 省 × 指标宽表；无数据保留 NaN，不填零。"""
    metrics = metrics or COMMON_METRICS
    d = obs.loc[
        obs["year"].eq(2024) & obs["comparison_eligible"].astype(bool) & obs["metric_code"].isin(metrics), :
    ]
    panel = d.pivot_table(
        index="region", columns="metric_code", values="standard_value", aggfunc="first"
    ).reindex(PROVINCE_NAMES)
    panel = panel.reindex(columns=metrics)
    out = provinces.set_index("province")[["adcode", "admin_type"]].join(panel, how="left").reset_index()
    return out.rename(columns={"province": "region"})


def standardized_new_employment(obs: pd.DataFrame, population: pd.DataFrame, provinces: pd.DataFrame) -> pd.DataFrame:
    """城镇新增就业的两种标准化候选。

    - 每万名年末常住人口：new_urban_employment / resident_population * 10000
    - 每万名年末16-59岁人口：new_urban_employment / population_16_59 * 10000
    分母年份/来源均在 population 表中显式记录；没有分母就留空，不估算。
    """
    emp = obs.loc[
        obs["year"].eq(2024) & obs["metric_code"].eq("new_urban_employment") & obs["comparison_eligible"].astype(bool),
        ["region", "standard_value"],
    ].rename(columns={"standard_value": "new_urban_employment_wan"})
    p = population.rename(columns={"province": "region"})[["region", "resident_population_wan", "population_16_59_wan", "source_id", "note"]]
    x = pd.DataFrame({"region": PROVINCE_NAMES}).merge(emp, on="region", how="left").merge(p, on="region", how="left")
    x["per_10k_resident"] = (x["new_urban_employment_wan"] / x["resident_population_wan"] * 10000).round(2)
    x["per_10k_16_59"] = (x["new_urban_employment_wan"] / x["population_16_59_wan"] * 10000).round(2)
    x["note"] = x["note"].fillna("未核验到同口径人口分母；不估算")
    return x


def correlations(obs: pd.DataFrame, metrics: list[str] | None = None) -> pd.DataFrame:
    """在已核验省份之间做 Spearman 相关；两两可用样本量单独记录。"""
    metrics = metrics or COMMON_METRICS
    d = obs.loc[obs["year"].eq(2024) & obs["comparison_eligible"].astype(bool) & obs["metric_code"].isin(metrics), :]
    panel = d.pivot_table(index="region", columns="metric_code", values="standard_value", aggfunc="first")
    rows = []
    for i, a in enumerate(metrics):
        for b in metrics[i + 1 :]:
            x = panel[[a, b]].dropna()
            n = len(x)
            if n < 4:
                continue
            rho = x[a].rank().corr(x[b].rank()) if n >= 3 else None
            rows.append({"metric_a": a, "metric_b": b, "pairwise_n": n, "spearman_rho": round(float(rho), 3) if rho == rho else None})
    return pd.DataFrame(rows).sort_values(["metric_a", "metric_b"])


def local_features(obs: pd.DataFrame, metrics: pd.DataFrame) -> pd.DataFrame:
    d = obs.loc[obs["year"].eq(2024) & ~obs["comparison_eligible"].astype(bool)].copy()
    d = d.merge(metrics[["metric_code", "metric_name", "definition_note"]], on="metric_code", how="left")
    return d[["region", "metric_code", "metric_name", "standard_value", "standard_unit", "source_title", "source_url", "notes"]].sort_values(["region", "metric_code"])


def youth_special(obs: pd.DataFrame, metrics: pd.DataFrame) -> pd.DataFrame:
    codes = [
        "youth_internship_posts", "youth_internship_participants", "youth_internship_visits",
        "graduated_2024_registered_unemployed", "graduated_2024_helped", "graduate_help_rate",
        "long_term_unemployed_youth_helped",
    ]
    d = obs.loc[obs["metric_code"].isin(codes)].copy()
    d = d.merge(metrics[["metric_code", "metric_name", "definition_note"]], on="metric_code", how="left")
    return d[["region", "metric_code", "metric_name", "standard_value", "standard_unit", "definition_note", "source_url"]].sort_values(["metric_code", "region"])


def labor_rights_table(obs: pd.DataFrame, metrics: pd.DataFrame) -> pd.DataFrame:
    codes = [
        "labor_dispute_cases_total", "labor_dispute_workers_involved", "mediation_success_rate",
        "arbitration_case_closure_rate", "labor_inspection_cases", "recovered_wages",
        "signed_labor_contracts_retroactive", "unpaid_wages_cases", "wage_arrears_platform_clues",
        "workers_paid_wages",
    ]
    d = obs.loc[obs["metric_code"].isin(codes)].copy()
    d = d.merge(metrics[["metric_code", "metric_name", "definition_note"]], on="metric_code", how="left")
    return d[["region", "metric_code", "metric_name", "standard_value", "standard_unit", "comparison_eligible", "definition_note", "source_url"]].sort_values(["metric_code", "region"])


def cross_year_continuity_audit(obs: pd.DataFrame) -> pd.DataFrame:
    """识别同一地区同一指标跨年重复出现的候选序列；不自动授予趋势可比资格。"""
    rows = []
    d = obs.loc[obs["year"].between(2020, 2025)].copy()
    for (region, code), g in d.groupby(["region", "metric_code"], dropna=False):
        years = sorted(g["year"].dropna().astype(int).unique().tolist())
        if len(years) < 2:
            continue
        units = sorted(g["standard_unit"].dropna().astype(str).unique().tolist())
        raw_units = sorted(g["raw_unit"].dropna().astype(str).unique().tolist())
        gaps = [f"{a}-{b}" for a, b in zip(years, years[1:]) if b - a > 1]
        titles = sorted(g["source_title"].dropna().astype(str).unique().tolist())
        eligible = bool(g["comparison_eligible"].astype(bool).all())
        statuses = sorted(g["verification_status"].dropna().astype(str).unique().tolist())
        if len(units) > 1 or len(raw_units) > 1:
            decision = "暂停：单位发生变化，需先统一或解释"
        elif not eligible:
            decision = "暂停：至少一年不具备横向比较资格"
        elif any("待" in x or "未核验" in x for x in statuses):
            decision = "暂停：至少一年来源/核验状态未完成"
        else:
            decision = "候选连续序列：仍需人工核对定义、对象、范围及统计制度"
        rows.append({
            "region": region, "metric_code": code, "years_observed": ";".join(map(str, years)),
            "n_years": len(years), "first_year": min(years), "last_year": max(years),
            "standard_units": ";".join(units), "raw_units": ";".join(raw_units),
            "n_distinct_source_titles": len(titles), "source_titles": " | ".join(titles),
            "all_years_comparison_eligible": eligible, "verification_statuses": " | ".join(statuses),
            "year_gaps": ";".join(gaps), "continuity_decision": decision,
            "trend_use_approved": False,
        })
    cols = ["region", "metric_code", "years_observed", "n_years", "first_year", "last_year",
            "standard_units", "raw_units", "n_distinct_source_titles", "source_titles",
            "all_years_comparison_eligible", "verification_statuses", "year_gaps",
            "continuity_decision", "trend_use_approved"]
    return pd.DataFrame(rows, columns=cols).sort_values(["region", "metric_code"]).reset_index(drop=True)
