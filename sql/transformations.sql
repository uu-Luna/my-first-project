-- 清洗与面板视图（SQLite）
CREATE VIEW v_observations_clean AS
SELECT
    o.region,
    o.year,
    o.metric_code,
    m.metric_name,
    o.raw_value,
    o.raw_unit,
    o.standard_value,
    o.standard_unit,
    o.source_id,
    o.source_title,
    o.source_url,
    o.source_tier,
    o.publisher,
    o.publish_date,
    o.retrieved_date,
    o.evidence_quote,
    o.comparison_eligible,
    o.notes,
    o.source_location,
    o.source_page,
    o.source_table,
    o.extraction_method,
    o.conversion_note,
    o.verification_status,
    o.comparability_level,
    o.comparability_reason,
    o.comparison_group,
    o.exclusion_reason,
    m.definition_note
FROM observations o
LEFT JOIN metric_dictionary m ON m.metric_code = o.metric_code;

CREATE VIEW v_panel_2024 AS
SELECT
    p.adcode,
    p.province,
    MAX(CASE WHEN o.metric_code = 'new_urban_employment' AND o.comparison_eligible = 1 THEN o.standard_value END) AS new_urban_employment,
    MAX(CASE WHEN o.metric_code = 'reemployed_unemployed' AND o.comparison_eligible = 1 THEN o.standard_value END) AS reemployed_unemployed,
    MAX(CASE WHEN o.metric_code = 'difficult_persons_employment' AND o.comparison_eligible = 1 THEN o.standard_value END) AS difficult_persons_employment,
    MAX(CASE WHEN o.metric_code = 'urban_survey_unemployment_rate' AND o.comparison_eligible = 1 THEN o.standard_value END) AS urban_survey_unemployment_rate,
    MAX(CASE WHEN o.metric_code = 'subsidized_vocational_training' AND o.comparison_eligible = 1 THEN o.standard_value END) AS subsidized_vocational_training,
    MAX(CASE WHEN o.metric_code = 'mediation_success_rate' AND o.comparison_eligible = 1 THEN o.standard_value END) AS mediation_success_rate,
    MAX(CASE WHEN o.metric_code = 'arbitration_case_closure_rate' AND o.comparison_eligible = 1 THEN o.standard_value END) AS arbitration_case_closure_rate,
    MAX(CASE WHEN o.metric_code = 'recovered_wages' AND o.comparison_eligible = 1 THEN o.standard_value END) AS recovered_wages,
    MAX(CASE WHEN o.metric_code = 'labor_inspection_cases' AND o.comparison_eligible = 1 THEN o.standard_value END) AS labor_inspection_cases
FROM provinces p
LEFT JOIN observations o
  ON o.region = p.province
 AND o.year = 2024
GROUP BY p.adcode, p.province;

CREATE VIEW v_standardized_2024 AS
SELECT
    p.province,
    p.new_urban_employment,
    pop.resident_population_wan,
    pop.population_16_59_wan,
    ROUND(p.new_urban_employment / pop.resident_population_wan * 10000, 2) AS per_10k_resident,
    ROUND(p.new_urban_employment / pop.population_16_59_wan * 10000, 2) AS per_10k_16_59
FROM v_panel_2024 p
LEFT JOIN population pop ON pop.province = p.province AND pop.year = 2024;

CREATE VIEW v_missingness_2024 AS
SELECT
    province,
    9 - (
      (CASE WHEN new_urban_employment IS NULL THEN 0 ELSE 1 END) +
      (CASE WHEN reemployed_unemployed IS NULL THEN 0 ELSE 1 END) +
      (CASE WHEN difficult_persons_employment IS NULL THEN 0 ELSE 1 END) +
      (CASE WHEN urban_survey_unemployment_rate IS NULL THEN 0 ELSE 1 END) +
      (CASE WHEN subsidized_vocational_training IS NULL THEN 0 ELSE 1 END) +
      (CASE WHEN mediation_success_rate IS NULL THEN 0 ELSE 1 END) +
      (CASE WHEN arbitration_case_closure_rate IS NULL THEN 0 ELSE 1 END) +
      (CASE WHEN recovered_wages IS NULL THEN 0 ELSE 1 END) +
      (CASE WHEN labor_inspection_cases IS NULL THEN 0 ELSE 1 END)
    ) AS missing_common_count
FROM v_panel_2024;


-- 2024指标覆盖：明确区分全部已收录观察与A/B可比较观察，避免把C级地方专题误读为可比数据。
CREATE VIEW v_metric_coverage_2024 AS
SELECT
    p.province,
    COUNT(DISTINCT o.metric_code) AS n_observed_metrics,
    COUNT(DISTINCT CASE WHEN o.comparison_eligible = 1 AND o.comparability_level IN ('A','B') THEN o.metric_code END) AS n_comparable_metrics,
    COUNT(DISTINCT CASE WHEN o.comparison_eligible = 0 OR o.comparability_level = 'C' THEN o.metric_code END) AS n_local_or_excluded_metrics,
    COUNT(o.metric_code) AS n_observations
FROM provinces p
LEFT JOIN observations o
  ON o.region = p.province AND o.year = 2024
GROUP BY p.province;

-- 来源核验概况：来源等级与逐条核验状态分别展示，不将转载全文等同于发布机构主站。
CREATE VIEW v_source_quality_2024 AS
SELECT
    region,
    source_id,
    source_title,
    source_tier,
    verification_status,
    COUNT(*) AS n_observations,
    SUM(CASE WHEN comparison_eligible = 1 THEN 1 ELSE 0 END) AS n_comparable_observations,
    SUM(CASE WHEN comparison_eligible = 0 THEN 1 ELSE 0 END) AS n_excluded_observations
FROM observations
WHERE year = 2024
GROUP BY region, source_id, source_title, source_tier, verification_status;


-- 跨年度连续性候选：仅列出同一地区同一指标至少出现两年的记录。
-- 本视图只筛选候选序列，不代表统计定义/制度已连续，也不自动授权趋势分析。
CREATE VIEW v_cross_year_continuity_candidates AS
SELECT
    region,
    metric_code,
    COUNT(DISTINCT year) AS n_years,
    MIN(year) AS first_year,
    MAX(year) AS last_year,
    COUNT(DISTINCT standard_unit) AS n_standard_units,
    COUNT(DISTINCT raw_unit) AS n_raw_units,
    SUM(CASE WHEN comparison_eligible = 0 OR comparability_level = 'C' THEN 1 ELSE 0 END) AS n_excluded_year_observations,
    SUM(CASE WHEN verification_status LIKE '%待%' OR verification_status LIKE '%未核验%' THEN 1 ELSE 0 END) AS n_pending_verification,
    GROUP_CONCAT(DISTINCT source_title) AS source_titles,
    0 AS trend_use_approved
FROM observations
WHERE year BETWEEN 2020 AND 2025
GROUP BY region, metric_code
HAVING COUNT(DISTINCT year) >= 2;

-- 省份比较资格总览：同时显示观察覆盖、A/B可比记录和核心就业指标是否进入主面板。
CREATE VIEW v_province_comparison_eligibility AS
SELECT
    p.province,
    COUNT(CASE WHEN o.year = 2024 THEN 1 END) AS n_2024_observations,
    COUNT(CASE WHEN o.year = 2024 AND o.comparison_eligible = 1 AND o.comparability_level IN ('A','B') THEN 1 END) AS n_2024_comparable_observations,
    MAX(CASE WHEN o.year = 2024 AND o.metric_code = 'new_urban_employment'
              AND o.comparison_eligible = 1 AND o.comparability_level IN ('A','B') THEN 1 ELSE 0 END) AS in_new_employment_comparison,
    MAX(CASE WHEN o.year = 2024 AND o.metric_code = 'reemployed_unemployed'
              AND o.comparison_eligible = 1 AND o.comparability_level IN ('A','B') THEN 1 ELSE 0 END) AS in_reemployment_comparison,
    MAX(CASE WHEN o.year = 2024 AND o.metric_code = 'difficult_persons_employment'
              AND o.comparison_eligible = 1 AND o.comparability_level IN ('A','B') THEN 1 ELSE 0 END) AS in_difficult_employment_comparison
FROM provinces p
LEFT JOIN observations o ON o.region = p.province
GROUP BY p.province;
