"""用 Plotly 生成真实图表（HTML，可直接打开）。"""

from __future__ import annotations

import json
from pathlib import Path

import pandas as pd
import plotly.express as px
import plotly.graph_objects as go

from .config import FIGURES, GEOJSON


def _write(fig: go.Figure, name: str) -> Path:
    FIGURES.mkdir(parents=True, exist_ok=True)
    path = FIGURES / name
    fig.write_html(str(path), include_plotlyjs="cdn", full_html=True)
    return path


def _geojson() -> dict:
    return json.loads(GEOJSON.read_text(encoding="utf-8"))


def _feature_idkey() -> str:
    gj = _geojson()
    props = gj["features"][0]["properties"]
    return "properties.adcode" if "adcode" in props else "properties.name"


def _province_locations(provinces: pd.DataFrame) -> pd.DataFrame:
    gj = _geojson()
    rows = []
    for f in gj["features"]:
        p = f["properties"]
        rows.append({"adcode": str(p.get("adcode", "")), "geo_name": p.get("name", "")})
    return pd.DataFrame(rows)


def map_new_employment(panel: pd.DataFrame, provinces: pd.DataFrame) -> Path:
    gj = _geojson()
    geo = _province_locations(provinces)
    x = provinces[["adcode", "province"]].astype(str).merge(panel[["region", "new_urban_employment"]], left_on="province", right_on="region", how="left")
    x = x.merge(geo, on="adcode", how="left")
    x["adcode"] = x["adcode"].astype(str)
    # 只保留 31 个大陆省份
    x = x[x["province"].isin(provinces["province"])]
    available = x[x["new_urban_employment"].notna()].copy()
    missing = x[x["new_urban_employment"].isna()].copy()
    fig = go.Figure()
    fig.add_trace(go.Choropleth(
        geojson=gj, locations=available["adcode"].astype(str), z=available["new_urban_employment"],
        featureidkey="properties.adcode", colorscale="Blues", marker_line_width=0.5,
        colorbar_title="万人", text=available["province"], hovertext=available["province"],
        hovertemplate="%{text}<br>城镇新增就业：%{z:.2f}万人<extra></extra>", name="有数据",
    ))
    if len(missing):
        fig.add_trace(go.Choropleth(
            geojson=gj, locations=missing["adcode"].astype(str), z=[0] * len(missing),
            featureidkey="properties.adcode", colorscale=[[0, "#d9d9d9"], [1, "#d9d9d9"]],
            showscale=False, marker_line_width=0.5, text=missing["province"], name="缺失（未收集到）",
            hovertemplate="%{text}<br>缺失：未收集到官方同口径数据<extra></extra>",
        ))
    fig.update_geos(fitbounds="locations", visible=False)
    fig.update_layout(title="2024 年城镇新增就业：31 个省级行政区（只展示已核验的 10 省，其余为缺失）",
                      margin=dict(l=0, r=0, t=50, b=0), legend=dict(orientation="h", y=1.02))
    return _write(fig, "01_new_employment_map_2024.html")


def national_trend(df: pd.DataFrame) -> Path:
    fig = px.line(df.sort_values("year"), x="year", y="value", markers=True,
                  labels={"year": "年份", "value": "万人"},
                  title="全国城镇新增就业（国家统计局公报口径，2021–2024）")
    fig.update_layout(template="simple_white")
    return _write(fig, "02_national_employment_trend.html")


def province_comparison(panel: pd.DataFrame) -> Path:
    d = panel[["region", "new_urban_employment"]].dropna().sort_values("new_urban_employment", ascending=True)
    fig = px.bar(d, x="new_urban_employment", y="region", orientation="h",
                 labels={"region": "省份", "new_urban_employment": "城镇新增就业（万人）"},
                 title="2024 城镇新增就业：已核验 10 省（不是31省全国排名）")
    fig.update_layout(template="simple_white", height=450)
    return _write(fig, "03_province_new_employment_bar.html")


def supply_outcome_scatter(panel: pd.DataFrame) -> Path:
    d = panel.dropna(subset=["new_urban_employment", "subsidized_vocational_training"]).copy()
    d["province"] = d["region"]
    fig = px.scatter(d, x="subsidized_vocational_training", y="new_urban_employment", text="province",
                     labels={"subsidized_vocational_training": "补贴性职业技能培训（万人次）", "new_urban_employment": "城镇新增就业（万人）"},
                     title="就业服务供给（技能培训）与就业结果：已核验省份的生态相关，不代表因果")
    fig.update_traces(textposition="top center", marker=dict(size=11))
    fig.update_layout(template="simple_white")
    return _write(fig, "04_supply_outcome_scatter.html")


def youth_chart(youth: pd.DataFrame) -> Path:
    d = youth.copy()
    labels = {"youth_internship_posts": "见习岗位（万个）", "youth_internship_participants": "见习人数（万人）", "youth_internship_visits": "见习人次（万人次）"}
    d["metric_label"] = d["metric_code"].map(labels).fillna(d["metric_name"])
    fig = px.bar(d, x="region", y="standard_value", color="metric_label", barmode="group",
                 labels={"region": "省份", "standard_value": "数值（单位见颜色图例）", "metric_label": "指标（口径不同，不能直接相加）"},
                 title="青年就业见习：不同省份公布单位/对象不同，不能直接比较或相加")
    fig.update_layout(template="simple_white")
    return _write(fig, "05_youth_employment_chart.html")


def labor_rights_chart(rights: pd.DataFrame) -> Path:
    d = rights[rights["metric_code"].isin(["mediation_success_rate", "arbitration_case_closure_rate"])].copy()
    fig = px.bar(d, x="region", y="standard_value", color="metric_name", barmode="group",
                 labels={"region": "省份", "standard_value": "%", "metric_name": "指标"},
                 title="劳动人事争议处理率：调解成功率与仲裁结案率（只反映流程结果，不代表权益保障总体水平）")
    fig.update_layout(template="simple_white")
    return _write(fig, "06_labor_rights_chart.html")


def disclosure_map(disclosure: pd.DataFrame, provinces: pd.DataFrame) -> Path:
    gj = _geojson()
    geo = _province_locations(provinces)
    x = provinces[["adcode", "province"]].astype(str).merge(disclosure[["province", "disclosure_score", "verified_available"]], on="province", how="left")
    x = x.merge(geo, on="adcode", how="left")
    fig = go.Figure(go.Choropleth(
        geojson=gj, locations=x["adcode"].astype(str), z=x["disclosure_score"],
        featureidkey="properties.adcode", colorscale="Greens", marker_line_width=0.5,
        colorbar_title="0-1", text=x["province"], customdata=x["verified_available"],
        hovertemplate="%{text}<br>核验指标数：%{customdata}<br>覆盖度代理：%{z:.2f}<extra></extra>",
    ))
    fig.update_geos(fitbounds="locations", visible=False)
    fig.update_layout(title="数据可得性代理（本项目检索到的官方指标覆盖度；不是治理水平）", margin=dict(l=0, r=0, t=50, b=0))
    return _write(fig, "07_data_disclosure_map.html")


def standardized_chart(std: pd.DataFrame) -> Path:
    d = std.dropna(subset=["per_10k_resident"]).copy()
    fig = px.bar(d.sort_values("per_10k_resident"), x="per_10k_resident", y="region", orientation="h",
                 labels={"region": "省份", "per_10k_resident": "每万名年末常住人口城镇新增就业人数"},
                 title="城镇化就业强度标准化候选1：每万名年末常住人口（仅5省有同口径分母）")
    fig.update_layout(template="simple_white")
    return _write(fig, "08_standardized_per_10k_resident.html")
