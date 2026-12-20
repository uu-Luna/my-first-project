"""项目路径与常量。"""

from __future__ import annotations

from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
DATA = ROOT / "data"
RAW = DATA / "raw"
REF = DATA / "reference"
STAGING = DATA / "staging"
PROCESSED = DATA / "processed"
REPORTS = ROOT / "reports"
FIGURES = ROOT / "outputs" / "charts" / "html"
DOCS = ROOT / "docs"

RAW_OBS = RAW / "official_observations.csv"
RAW_NATIONAL = RAW / "national_trend.csv"
PROVINCES_CSV = REF / "provinces.csv"
METRICS_CSV = REF / "metric_dictionary.csv"
POP_CSV = REF / "population_2024.csv"
GEOJSON = REF / "china_provinces.json"
DB_PATH = PROCESSED / "china_employment.sqlite"

# 目标省 31 个，不含港澳台
PROVINCE_NAMES = [
    "北京", "天津", "河北", "山西", "内蒙古", "辽宁", "吉林", "黑龙江",
    "上海", "江苏", "浙江", "安徽", "福建", "江西", "山东", "河南",
    "湖北", "湖南", "广东", "广西", "海南", "重庆", "四川", "贵州",
    "云南", "西藏", "陕西", "甘肃", "青海", "宁夏", "新疆",
]

# 2024 年全国横向比较候选指标（定义一致才进入正式比较）
COMMON_METRICS = [
    "new_urban_employment",
    "reemployed_unemployed",
    "difficult_persons_employment",
    "urban_survey_unemployment_rate",
    "subsidized_vocational_training",
    "mediation_success_rate",
    "arbitration_case_closure_rate",
    "recovered_wages",
    "labor_inspection_cases",
]

DISCLOSURE_METRICS = [
    "new_urban_employment",
    "reemployed_unemployed",
    "difficult_persons_employment",
    "urban_survey_unemployment_rate",
    "subsidized_vocational_training",
    "mediation_success_rate",
    "arbitration_case_closure_rate",
    "recovered_wages",
    "labor_inspection_cases",
    "youth_internship_any",
]
