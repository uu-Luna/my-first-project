-- 原始层 / 字典层 / 参考层
DROP VIEW IF EXISTS v_observations_clean;
DROP VIEW IF EXISTS v_panel_2024;
DROP VIEW IF EXISTS v_standardized_2024;
DROP VIEW IF EXISTS v_missingness_2024;
DROP VIEW IF EXISTS v_metric_coverage_2024;
DROP VIEW IF EXISTS v_source_quality_2024;
DROP VIEW IF EXISTS v_cross_year_continuity_candidates;

CREATE TABLE IF NOT EXISTS provinces (
    adcode TEXT PRIMARY KEY,
    province TEXT NOT NULL UNIQUE,
    admin_type TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS metric_dictionary (
    metric_code TEXT PRIMARY KEY,
    metric_name TEXT NOT NULL,
    original_metric_names TEXT,
    definition TEXT,
    statistical_object TEXT,
    statistical_scope TEXT,
    statistical_period TEXT,
    standard_unit TEXT,
    raw_unit TEXT,
    conversion_rule TEXT,
    numerator TEXT,
    denominator TEXT,
    data_source_type TEXT,
    comparability_level TEXT,
    exclusion_conditions TEXT,
    known_limitations TEXT,
    comparison_eligible INTEGER,
    definition_note TEXT
);
CREATE TABLE IF NOT EXISTS observations (
    region TEXT NOT NULL,
    year INTEGER NOT NULL,
    metric_code TEXT NOT NULL,
    raw_value REAL,
    raw_unit TEXT,
    standard_value REAL,
    standard_unit TEXT,
    source_id TEXT,
    source_title TEXT,
    source_url TEXT,
    source_tier INTEGER,
    publisher TEXT,
    publish_date TEXT,
    retrieved_date TEXT,
    evidence_quote TEXT,
    comparison_eligible INTEGER,
    notes TEXT,
    source_location TEXT,
    source_page TEXT,
    source_table TEXT,
    extraction_method TEXT,
    conversion_note TEXT,
    verification_status TEXT,
    verification_note TEXT,
    comparability_level TEXT,
    comparability_reason TEXT,
    comparison_group TEXT,
    exclusion_reason TEXT,
    PRIMARY KEY (region, year, metric_code)
);
CREATE TABLE IF NOT EXISTS population (
    province TEXT NOT NULL,
    year INTEGER NOT NULL,
    resident_population_wan REAL,
    population_16_59_wan REAL,
    source_id TEXT,
    note TEXT,
    PRIMARY KEY (province, year)
);
CREATE TABLE IF NOT EXISTS national_trend (
    year INTEGER NOT NULL,
    metric_code TEXT NOT NULL,
    value REAL,
    unit TEXT,
    source_id TEXT,
    derivation_note TEXT,
    PRIMARY KEY (year, metric_code)
);
