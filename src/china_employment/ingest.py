"""数据读取与 staging 清洗。"""

from __future__ import annotations

import pandas as pd

from .config import (
    GEOJSON, METRICS_CSV, POP_CSV, PROVINCES_CSV, RAW_NATIONAL, RAW_OBS,
)


def load_observations() -> pd.DataFrame:
    df = pd.read_csv(RAW_OBS, encoding="utf-8-sig", dtype={"year": int, "source_tier": int})
    df["comparison_eligible"] = df["comparison_eligible"].astype(str).str.lower().eq("true")
    return df


def load_provinces() -> pd.DataFrame:
    return pd.read_csv(PROVINCES_CSV, encoding="utf-8-sig")


def load_metrics() -> pd.DataFrame:
    df = pd.read_csv(METRICS_CSV, encoding="utf-8-sig")
    if "comparison_eligible" in df.columns:
        df["comparison_eligible"] = df["comparison_eligible"].astype(str).str.lower().eq("true")
    return df


def load_population() -> pd.DataFrame:
    df = pd.read_csv(POP_CSV, encoding="utf-8-sig")
    df["population_16_59_wan"] = pd.to_numeric(df["population_16_59_wan"], errors="coerce")
    return df


def load_national_trend() -> pd.DataFrame:
    return pd.read_csv(RAW_NATIONAL, encoding="utf-8-sig")


def load_geojson_text() -> str:
    return GEOJSON.read_text(encoding="utf-8")
