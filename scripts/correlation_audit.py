"""重算职业技能培训与城镇新增就业的 Spearman 相关，并输出样本与规则。"""

from __future__ import annotations

import json
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "data/processed"


def main():
    obs = pd.read_csv(ROOT / "data/raw/official_observations.csv", encoding="utf-8-sig")

    # 规则：2024年、两个指标同时存在、仅A/B级、值非缺失；按省份配对后计算。
    d = obs[
        (obs["year"] == 2024)
        & obs["metric_code"].isin(["new_urban_employment", "subsidized_vocational_training"])
        & obs["comparability_level"].isin(["A", "B"])
    ]
    panel = d.pivot_table(
        index="region", columns="metric_code", values="standard_value", aggfunc="first"
    ).dropna()
    panel = panel.rename(columns={
        "new_urban_employment": "new_urban_employment_wan",
        "subsidized_vocational_training": "subsidized_vocational_training_wan_person_times",
    }).sort_index()
    panel.to_csv(OUT / "correlation_training_new_employment_sample.csv", encoding="utf-8-sig")

    x = panel["subsidized_vocational_training_wan_person_times"]
    y = panel["new_urban_employment_wan"]
    rho = float(x.rank(method="average").corr(y.rank(method="average")))
    result = {
        "metrics": {
            "x": "subsidized_vocational_training",
            "y": "new_urban_employment",
        },
        "year": 2024,
        "comparability_filter": "A/B only",
        "missing_policy": "pairwise complete cases; no imputation",
        "n": int(len(panel)),
        "provinces": panel.index.tolist(),
        "spearman_rho": round(rho, 6),
        "interpretation": "small-sample exploratory correlation; not causal",
        "code": "scripts/correlation_audit.py",
    }
    (OUT / "correlation_training_new_employment.json").write_text(
        json.dumps(result, ensure_ascii=False, indent=2), encoding="utf-8"
    )
    print(json.dumps(result, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
