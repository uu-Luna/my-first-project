-- 分析视图/查询示例
-- 1) 已核验省份的指标覆盖
SELECT province, n_observed_metrics, n_comparable_metrics, n_local_or_excluded_metrics, n_observations
FROM v_metric_coverage_2024
ORDER BY n_comparable_metrics DESC, n_observed_metrics DESC, province;

-- 2) 2024 年已核验的共同指标省份（不做无数据省份的全国均值）
SELECT province,
       new_urban_employment,
       reemployed_unemployed,
       difficult_persons_employment,
       urban_survey_unemployment_rate,
       subsidized_vocational_training,
       mediation_success_rate,
       arbitration_case_closure_rate,
       recovered_wages,
       labor_inspection_cases
FROM v_panel_2024
WHERE new_urban_employment IS NOT NULL
ORDER BY new_urban_employment DESC;

-- 3) 地方特色指标（不进入全国共同比较）
SELECT region, metric_code, metric_name, standard_value, standard_unit, notes
FROM v_observations_clean
WHERE year = 2024 AND comparison_eligible = 0
ORDER BY region, metric_code;

-- 4) 标准化候选（仅对有人口分母的省份）
SELECT province, new_urban_employment, resident_population_wan,
       per_10k_resident, per_10k_16_59
FROM v_standardized_2024
WHERE new_urban_employment IS NOT NULL;


-- 5) 来源级核验状态与比较资格分布（转载/待复核来源不会被误称为主站原始发布）。
SELECT region, source_title, source_tier, verification_status,
       n_observations, n_comparable_observations, n_excluded_observations
FROM v_source_quality_2024
ORDER BY region, source_title;

-- 6) 明确检查C级记录没有进入主比较数据。
SELECT region, year, metric_code, raw_value, raw_unit, source_title,
       verification_status, comparability_level, exclusion_reason
FROM v_observations_clean
WHERE year = 2024 AND comparability_level = 'C'
ORDER BY region, metric_code;


-- 7) 跨年序列候选审查。n_standard_units/n_raw_units 不为1时必须先解释单位变化；
-- 即使单位一致，trend_use_approved 仍为0，需人工核验定义、对象、范围和统计制度。
SELECT region, metric_code, n_years, first_year, last_year,
       n_standard_units, n_raw_units, n_excluded_year_observations,
       n_pending_verification, source_titles, trend_use_approved
FROM v_cross_year_continuity_candidates
ORDER BY region, metric_code;
