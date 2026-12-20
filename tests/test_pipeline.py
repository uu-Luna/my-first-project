"""项目测试：数据质量、口径边界、缺失处理和标准化/查询可复现性。"""

from __future__ import annotations

import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

import pandas as pd  # noqa: E402

from china_employment import analyze, ingest, validate  # noqa: E402
from china_employment.config import PROVINCE_NAMES, PROCESSED, DB_PATH  # noqa: E402


class PipelineTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.obs = ingest.load_observations()
        cls.provinces = ingest.load_provinces()
        cls.metrics = ingest.load_metrics()
        cls.population = ingest.load_population()
        cls.national = ingest.load_national_trend()

    def test_scope_is_31_mainland_provinces(self):
        self.assertEqual(len(self.provinces), 31)
        self.assertEqual(set(self.provinces["province"]), set(PROVINCE_NAMES))
        for excluded in ("香港", "澳门", "台湾"):
            self.assertNotIn(excluded, set(self.provinces["province"]))

    def test_validation_passes_and_sources_are_official(self):
        result = validate.validate_observations(self.obs, self.provinces, self.metrics)
        self.assertTrue(result["ok"], result["issues"].to_string(index=False))
        self.assertTrue(self.obs["source_tier"].isin([1, 2]).all())
        self.assertTrue((self.obs["source_url"].astype(str).str.startswith("http")).all())
        self.assertFalse(self.obs.duplicated(["region", "year", "metric_code"]).any())

    def test_19_provinces_have_comparable_2024_new_employment_data(self):
        panel = analyze.build_panel(self.obs, self.provinces)
        self.assertEqual(len(panel), 31)
        self.assertEqual(int(panel["new_urban_employment"].notna().sum()), 19)
        self.assertTrue(pd.isna(panel.loc[panel["region"].eq("河北"), "new_urban_employment"]).item())

    def test_missing_is_not_zero_filled(self):
        panel = analyze.build_panel(self.obs, self.provinces)
        self.assertTrue(pd.isna(panel.loc[panel["region"].eq("河北"), "new_urban_employment"]).item())
        self.assertAlmostEqual(float(panel.loc[panel["region"].eq("山西"), "new_urban_employment"].iloc[0]), 47.03, places=2)

    def test_non_comparable_metrics_are_excluded(self):
        audit = validate.comparability_audit(self.obs, self.metrics).set_index("metric_code")
        self.assertEqual(audit.loc["labor_dispute_cases_total", "comparison_status"], "excluded")
        self.assertEqual(audit.loc["public_employment_service_orgs", "comparison_status"], "excluded")
        self.assertEqual(audit.loc["youth_internship_posts", "comparison_status"], "excluded")
        self.assertEqual(audit.loc["youth_internship_participants", "comparison_status"], "excluded")

    def test_chongqing_official_hr_bulletin_enters_common_panel(self):
        cq = self.obs[self.obs["region"].eq("重庆") & self.obs["year"].eq(2024)]
        self.assertEqual(len(cq), 5)
        core = cq[cq["metric_code"].isin(["new_urban_employment", "reemployed_unemployed", "difficult_persons_employment", "urban_survey_unemployment_rate"])]
        self.assertEqual(len(core), 4)
        self.assertTrue(core["comparison_eligible"].all())
        youth = cq[cq["metric_code"].eq("youth_internship_participants")].iloc[0]
        self.assertFalse(bool(youth["comparison_eligible"]))

    def test_shanxi_and_yunnan_2024_core_employment_data_added(self):
        for province, expected in {"山西": 47.03, "云南": 51.03}.items():
            row = self.obs[(self.obs["region"].eq(province)) & (self.obs["metric_code"].eq("new_urban_employment"))].iloc[0]
            self.assertAlmostEqual(float(row["standard_value"]), expected, places=2)
            self.assertTrue(bool(row["comparison_eligible"]))
        shanxi_local = self.obs[(self.obs["region"].eq("山西")) & (self.obs["metric_code"].eq("employment_service_visits"))].iloc[0]
        self.assertFalse(bool(shanxi_local["comparison_eligible"]))

    def test_xinjiang_xpcc_scope_is_excluded_from_common_comparison(self):
        xj = self.obs[self.obs["region"].eq("新疆") & self.obs["year"].eq(2024)]
        self.assertEqual(len(xj), 15)
        core = xj[xj["metric_code"].isin(["new_urban_employment", "reemployed_unemployed", "difficult_persons_employment"])]
        self.assertEqual(len(core), 3)
        self.assertFalse(core["comparison_eligible"].any())
        self.assertTrue(core["notes"].str.contains("兵团").all())

    def test_units_converted_before_comparison(self):
        # 上海困难人员 76677 人 -> 7.6677 万人
        row = self.obs[(self.obs["region"] == "上海") & (self.obs["metric_code"] == "difficult_persons_employment")].iloc[0]
        self.assertAlmostEqual(float(row["standard_value"]), 7.6677, places=4)
        # 广东劳动保障监察 11482 件 -> 1.1482 万件
        row = self.obs[(self.obs["region"] == "广东") & (self.obs["metric_code"] == "labor_inspection_cases")].iloc[0]
        self.assertAlmostEqual(float(row["standard_value"]), 1.1482, places=4)

    def test_standardization_only_where_population_denominator_verified(self):
        std = analyze.standardized_new_employment(self.obs, self.population, self.provinces)
        sh = std[std["region"] == "上海"].iloc[0]
        self.assertAlmostEqual(float(sh["per_10k_resident"]), 250.66, places=2)
        sd = std[std["region"] == "山东"].iloc[0]
        self.assertAlmostEqual(float(sd["per_10k_16_59"]), 215.21, places=2)
        bj = std[std["region"] == "北京"].iloc[0]
        self.assertTrue(pd.isna(bj["per_10k_16_59"]))

    def test_missingness_and_disclosure_outputs(self):
        miss = validate.missingness(self.obs)
        self.assertEqual(len(miss), 31)
        self.assertEqual(int(miss.loc[miss["province"] == "北京", "available_common_count"].iloc[0]), 2)
        self.assertEqual(int(miss.loc[miss["province"] == "河北", "available_common_count"].iloc[0]), 0)
        hebei = self.obs[self.obs["region"].eq("河北") & self.obs["year"].eq(2024)]
        self.assertEqual(len(hebei), 3)
        self.assertFalse(hebei["comparison_eligible"].any())
        disc = validate.disclosure_score(self.obs)
        self.assertAlmostEqual(float(disc.loc[disc["province"] == "四川", "disclosure_score"].iloc[0]), 1.0)

    def test_supply_outcome_correlation_is_explicitly_exploratory(self):
        corr = analyze.correlations(self.obs)
        row = corr[(corr["metric_a"] == "new_urban_employment") & (corr["metric_b"] == "subsidized_vocational_training")].iloc[0]
        self.assertEqual(int(row["pairwise_n"]), 10)
        self.assertAlmostEqual(float(row["spearman_rho"]), 0.406, places=2)

    def test_cross_year_continuity_audit_never_auto_approves_trends(self):
        audit = analyze.cross_year_continuity_audit(self.obs)
        self.assertGreaterEqual(len(audit), 1)
        self.assertTrue((audit["trend_use_approved"] == False).all())
        zhejiang_new = audit[(audit["region"] == "浙江") & (audit["metric_code"] == "new_urban_employment")].iloc[0]
        self.assertEqual(zhejiang_new["years_observed"], "2023;2024;2025")
        self.assertIn("待二次核验", zhejiang_new["verification_statuses"])
        self.assertIn("暂停", zhejiang_new["continuity_decision"])

    def test_national_trend_values(self):
        values = self.national.sort_values("year")["value"].tolist()
        self.assertEqual(values, [1269, 1206, 1244, 1256])

    def test_evidence_fields_and_observation_count(self):
        self.assertEqual(len(self.obs), 204)
        for col in ["source_location", "source_page", "source_table", "extraction_method",
                    "conversion_note", "verification_status", "comparability_level",
                    "comparability_reason", "comparison_group", "exclusion_reason"]:
            self.assertIn(col, self.obs.columns)
            self.assertFalse(self.obs[col].astype(str).str.strip().eq("").any(), col)

    def test_per_record_comparability_levels(self):
        self.assertEqual(self.obs["comparability_level"].value_counts().to_dict(), {"C": 109, "A": 79, "B": 16})
        self.assertTrue(self.obs.loc[~self.obs["comparison_eligible"], "comparability_level"].eq("C").all())
        self.assertTrue(self.obs.loc[self.obs["comparison_eligible"], "comparability_level"].isin(["A", "B"]).all())

    def test_metric_dictionary_research_fields(self):
        for col in ["original_metric_names", "definition", "statistical_object", "statistical_scope",
                    "statistical_period", "standard_unit", "raw_unit", "conversion_rule",
                    "numerator", "denominator", "data_source_type", "comparability_level",
                    "exclusion_conditions", "known_limitations"]:
            self.assertIn(col, self.metrics.columns)
        self.assertFalse(self.metrics["definition"].astype(str).str.strip().eq("").any())
        self.assertTrue({"job_to_seeker_ratio", "registered_unemployment_rate",
                         "youth_internship_posts", "youth_internship_participants"}.issubset(set(self.metrics["metric_code"])))

    def test_docs_counts_match_current_data(self):
        readme = (ROOT / "README.md").read_text(encoding="utf-8")
        self.assertIn("19 / 31", readme)
        self.assertIn("204 条", readme)
        self.assertIn("浙江 2023 年历史 12 条", readme)
        self.assertIn("已核验 202 条", readme)
        self.assertIn("待二次核验 2 条", readme)
        self.assertNotIn("132 条", readme)
        self.assertNotIn("只覆盖 12 个省份", readme)

    def test_sql_views_and_pipeline_outputs_exist(self):
        self.assertTrue(DB_PATH.exists())
        self.assertTrue((PROCESSED / "panel_2024_31prov.csv").exists())
        self.assertTrue((PROCESSED / "comparability_audit.csv").exists())
        sql_panel = pd.read_csv(PROCESSED / "panel_2024_from_sql.csv", encoding="utf-8-sig")
        self.assertEqual(len(sql_panel), 31)
        self.assertEqual(int(sql_panel["new_urban_employment"].notna().sum()), 19)
        coverage = pd.read_csv(PROCESSED / "sql_metric_coverage_2024.csv", encoding="utf-8-sig")
        self.assertEqual(len(coverage), 31)
        hebei = coverage.loc[coverage["province"].eq("河北")].iloc[0]
        self.assertEqual(int(hebei["n_observed_metrics"]), 3)
        self.assertEqual(int(hebei["n_comparable_metrics"]), 0)
        self.assertEqual(int(hebei["n_local_or_excluded_metrics"]), 3)
        xj = coverage.loc[coverage["province"].eq("新疆")].iloc[0]
        self.assertEqual(int(xj["n_observed_metrics"]), 15)
        self.assertEqual(int(xj["n_comparable_metrics"]), 0)
        self.assertTrue((coverage["n_comparable_metrics"] <= coverage["n_observed_metrics"]).all())
        eligibility = pd.read_csv(PROCESSED / "sql_province_comparison_eligibility.csv", encoding="utf-8-sig")
        self.assertEqual(len(eligibility), 31)
        self.assertEqual(int(eligibility["in_new_employment_comparison"].sum()), 19)
        self.assertEqual(int(eligibility.loc[eligibility["province"].eq("新疆"), "in_new_employment_comparison"].iloc[0]), 0)
        continuity = pd.read_csv(PROCESSED / "cross_year_continuity_audit.csv", encoding="utf-8-sig")
        self.assertGreaterEqual(len(continuity), 1)
        self.assertFalse(continuity["trend_use_approved"].astype(bool).any())
        sql_continuity = pd.read_csv(PROCESSED / "sql_cross_year_continuity_candidates.csv", encoding="utf-8-sig")
        self.assertEqual(len(sql_continuity), len(continuity))
        self.assertTrue((sql_continuity["trend_use_approved"] == 0).all())
        source_quality = pd.read_csv(PROCESSED / "sql_source_quality_2024.csv", encoding="utf-8-sig")
        self.assertTrue({"source_tier", "verification_status", "n_excluded_observations"}.issubset(source_quality.columns))

    def test_final_deliverables_exist(self):
        self.assertTrue((ROOT / "outputs/dashboard/index.html").exists())
        dashboard = (ROOT / "outputs/dashboard/index.html").read_text(encoding="utf-8")
        self.assertIn("中国省际就业服务与劳动力市场分析", dashboard)
        self.assertEqual(len(list((ROOT / "outputs/charts/png").glob("*.png"))), 11)
        self.assertGreaterEqual(len(list((ROOT / "outputs/charts/svg").glob("*.svg"))), 2)
        self.assertTrue((ROOT / "reports/final_report.docx").exists())
        pdf = ROOT / "reports/final_report.pdf"
        self.assertTrue(pdf.exists())
        self.assertEqual(pdf.read_bytes()[:5], b"%PDF-")
        self.assertTrue((ROOT / "docs/final_acceptance.md").exists())


if __name__ == "__main__":
    unittest.main()
