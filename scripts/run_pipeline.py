"""端到端运行入口。

    python scripts/run_pipeline.py

输出：
- data/staging/observations_clean.csv
- data/processed/*.csv
- data/processed/china_employment.sqlite
- outputs/charts/html/*.html
"""

from __future__ import annotations

import json
import sqlite3
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

import pandas as pd  # noqa: E402

from china_employment import analyze, ingest, validate, visualize  # noqa: E402
from china_employment.config import (  # noqa: E402
    COMMON_METRICS, DB_PATH, PROCESSED, REPORTS, STAGING,
)


def _write_csv(df: pd.DataFrame, name: str) -> Path:
    out = PROCESSED / name
    out.parent.mkdir(parents=True, exist_ok=True)
    df.to_csv(out, index=False, encoding="utf-8-sig")
    return out


def build_sqlite(obs: pd.DataFrame, provinces: pd.DataFrame, metrics: pd.DataFrame,
                 population: pd.DataFrame, national: pd.DataFrame) -> sqlite3.Connection:
    if DB_PATH.exists():
        DB_PATH.unlink()
    conn = sqlite3.connect(DB_PATH)
    conn.executescript((ROOT / "sql" / "schema.sql").read_text(encoding="utf-8"))

    # 按 schema 列写入；布尔列转0/1
    p = provinces[["adcode", "province", "admin_type"]].copy()
    p["adcode"] = p["adcode"].astype(str)
    p.to_sql("provinces", conn, if_exists="append", index=False)

    m = metrics.copy()
    m["comparison_eligible"] = m["comparison_eligible"].astype(bool).astype(int)
    m.to_sql("metric_dictionary", conn, if_exists="append", index=False)

    o = obs.copy()
    o["comparison_eligible"] = o["comparison_eligible"].astype(bool).astype(int)
    o.to_sql("observations", conn, if_exists="append", index=False)

    pop = population.copy()
    pop.to_sql("population", conn, if_exists="append", index=False)

    nat = national.copy()
    nat.to_sql("national_trend", conn, if_exists="append", index=False)

    conn.executescript((ROOT / "sql" / "transformations.sql").read_text(encoding="utf-8"))
    conn.commit()
    return conn


def main() -> int:
    obs = ingest.load_observations()
    provinces = ingest.load_provinces()
    metrics = ingest.load_metrics()
    population = ingest.load_population()
    national = ingest.load_national_trend()

    result = validate.validate_observations(obs, provinces, metrics)
    if not result["ok"]:
        print("VALIDATION FAILED")
        print(result["issues"].to_string(index=False))
        return 1
    print("validation ok:", result["checks"])
    (PROCESSED / "data_quality_summary.json").write_text(
        json.dumps(result["checks"], ensure_ascii=False, indent=2), encoding="utf-8"
    )

    # staging：附上指标名与单位，保持一条记录可追溯
    clean = obs.merge(
        metrics[["metric_code", "metric_name", "definition_note"]],
        on="metric_code", how="left", suffixes=("", "_dict"),
    )
    STAGING.mkdir(parents=True, exist_ok=True)
    clean.to_csv(STAGING / "observations_clean.csv", index=False, encoding="utf-8-sig")

    # 审计、缺失、公开程度
    audit = validate.comparability_audit(obs, metrics)
    miss = validate.missingness(obs)
    disclose = validate.disclosure_score(obs)
    corr = analyze.correlations(obs)
    panel = analyze.build_panel(obs, provinces)
    std = analyze.standardized_new_employment(obs, population, provinces)
    local = analyze.local_features(obs, metrics)
    youth = analyze.youth_special(obs, metrics)
    rights = analyze.labor_rights_table(obs, metrics)
    continuity = analyze.cross_year_continuity_audit(obs)

    _write_csv(result["issues"], "data_quality_issues.csv")
    audit = audit
    if "comparability_level" in obs.columns:
        obs_audit_cols = [
            "region", "year", "metric_code", "raw_value", "raw_unit", "standard_value", "standard_unit",
            "source_id", "source_title", "source_url", "source_page", "source_location", "source_table",
            "extraction_method", "evidence_quote", "conversion_note", "verification_status",
            "comparison_eligible", "comparability_level", "comparability_reason", "comparison_group",
            "exclusion_reason",
        ]
        obs_audit_cols = [c for c in obs_audit_cols if c in obs.columns]
        _write_csv(obs[obs_audit_cols].copy(), "observation_comparability_audit.csv")
    _write_csv(audit, "comparability_audit.csv")
    _write_csv(miss, "missingness_2024.csv")
    _write_csv(disclose, "disclosure_score.csv")
    _write_csv(corr, "correlations_spearman.csv")
    _write_csv(panel, "panel_2024_31prov.csv")
    _write_csv(std, "standardized_new_employment_2024.csv")
    _write_csv(local, "local_features_2024.csv")
    _write_csv(youth, "youth_employment_2024.csv")
    _write_csv(rights, "labor_rights_2024.csv")
    _write_csv(continuity, "cross_year_continuity_audit.csv")

    # SQLite 版本 + SQL 面板（与 pandas 面板交叉验证行数/覆盖）
    conn = build_sqlite(obs, provinces, metrics, population, national)
    sql_panel = pd.read_sql_query("SELECT * FROM v_panel_2024", conn)
    sql_idx = pd.read_sql_query("SELECT * FROM v_missingness_2024", conn)
    sql_coverage = pd.read_sql_query("SELECT * FROM v_metric_coverage_2024 ORDER BY province", conn)
    sql_source_quality = pd.read_sql_query("SELECT * FROM v_source_quality_2024 ORDER BY region, source_title", conn)
    sql_continuity = pd.read_sql_query("SELECT * FROM v_cross_year_continuity_candidates ORDER BY region, metric_code", conn)
    sql_eligibility = pd.read_sql_query("SELECT * FROM v_province_comparison_eligibility ORDER BY province", conn)
    conn.close()
    _write_csv(sql_panel, "panel_2024_from_sql.csv")
    _write_csv(sql_idx, "missingness_2024_from_sql.csv")
    _write_csv(sql_coverage, "sql_metric_coverage_2024.csv")
    _write_csv(sql_source_quality, "sql_source_quality_2024.csv")
    _write_csv(sql_continuity, "sql_cross_year_continuity_candidates.csv")
    _write_csv(sql_eligibility, "sql_province_comparison_eligibility.csv")

    # 图表
    figs = []
    figs.append(visualize.map_new_employment(panel, provinces))
    figs.append(visualize.national_trend(national))
    figs.append(visualize.province_comparison(panel))
    figs.append(visualize.supply_outcome_scatter(panel))
    figs.append(visualize.youth_chart(youth))
    figs.append(visualize.labor_rights_chart(rights))
    figs.append(visualize.disclosure_map(disclose, provinces))
    figs.append(visualize.standardized_chart(std))
    print("figures written:", len(figs))

    # 摘要输出
    print("\n2024 panel coverage (rows with data):")
    print(panel["new_urban_employment"].notna().sum(), "provinces with new_urban_employment")
    print("comparability statuses:", audit["comparison_status"].value_counts().to_dict())
    print("correlations (top pairs):")
    print(corr.sort_values("spearman_rho", ascending=False).head(8).to_string(index=False))
    print("\nstandardized non-null:")
    print(std.loc[std["per_10k_resident"].notna(), ["region", "new_urban_employment_wan", "resident_population_wan", "per_10k_resident", "per_10k_16_59"]].to_string(index=False))
    print("\nDB:", DB_PATH)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
