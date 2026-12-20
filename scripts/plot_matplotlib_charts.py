"""用 pandas + matplotlib 生成最终静态图表（PNG/SVG）。

运行环境：用户本机 Python 3.14（已安装 pandas 和 matplotlib）。
所有数值都从正式数据层读取，不在代码中写死统计结果。
"""

from __future__ import annotations

import json
import os
from pathlib import Path

# 避免用户目录字体缓存被沙箱拒绝；同时在无显示环境使用 Agg 后端。
ROOT = Path(__file__).resolve().parents[1]
os.environ.setdefault("MPLCONFIGDIR", str(ROOT / ".mplconfig"))

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import pandas as pd  # noqa: E402
from matplotlib.patches import Patch  # noqa: E402

PROC = ROOT / "data/processed"
OUT = ROOT / "outputs/charts"
PNG = OUT / "png"
SVG = OUT / "svg"
PNG.mkdir(parents=True, exist_ok=True)
SVG.mkdir(parents=True, exist_ok=True)

plt.rcParams["font.sans-serif"] = ["Microsoft YaHei", "SimHei", "Arial Unicode MS"]
plt.rcParams["axes.unicode_minus"] = False
BLUE = "#2660A0"
TEAL = "#238C82"
ORANGE = "#DC8232"
RED = "#BE4646"
GRAY = "#B8BCC0"


def load_data():
    obs = pd.read_csv(ROOT / "data/raw/official_observations.csv", encoding="utf-8-sig")
    # 统一两个维度：比较等级（A/B/C）与核验状态（已核验/待二次核验）不混用。
    obs["is_verified"] = obs["verification_status"].astype(str).str.startswith("已核验")
    audit = pd.read_csv(PROC / "observation_comparability_audit.csv", encoding="utf-8-sig")
    return obs, audit


def footer(fig, text: str):
    fig.text(0.01, 0.012, text, fontsize=8, color="#5C6773", ha="left", va="bottom")


def save(fig, name: str, png=True, svg=False):
    if png:
        fig.savefig(PNG / f"{name}.png", dpi=160, bbox_inches="tight", facecolor="white")
    if svg:
        fig.savefig(SVG / f"{name}.svg", bbox_inches="tight", facecolor="white")
    plt.close(fig)


def barh(df, label, value, title, subtitle, name, color=BLUE, unit="", source_note="", svg=False):
    fig, ax = plt.subplots(figsize=(11, max(4.5, 0.34 * len(df) + 2.2)))
    d = df.dropna(subset=[value]).sort_values(value, ascending=True)
    colors = [ORANGE if str(x) == "C" else color for x in d["comparability_level"]] if "comparability_level" in d else color
    bars = ax.barh(d[label], d[value], color=colors, height=0.65)
    fig.text(0.01, 0.975, title, fontsize=15, fontweight="bold", ha="left")
    fig.text(0.01, 0.935, subtitle, fontsize=9, color="#5C6773", ha="left")
    ax.set_xlabel(("单位：" + unit) if unit else "数值", fontsize=9)
    ax.set_xlim(0, max(d[value]) * 1.16)
    ax.grid(axis="x", alpha=0.18)
    ax.set_axisbelow(True)
    for b, v in zip(bars, d[value]):
        ax.text(b.get_width() + max(d[value]) * 0.01, b.get_y() + b.get_height() / 2,
                f"{v:.2f}" if isinstance(v, float) else str(v), va="center", fontsize=8)
    ax.tick_params(axis="y", labelsize=9)
    footer(fig, source_note)
    fig.subplots_adjust(left=0.22, right=0.96, top=0.84, bottom=0.16)
    save(fig, name, svg=svg)


def grouped_two_panels(obs, filename):
    """失业人员再就业 vs 就业困难人员就业：两个面板，避免不同样本混在同一坐标。"""
    d1 = obs[(obs.year == 2024) & (obs.metric_code == "reemployed_unemployed") & obs.comparability_level.isin(["A", "B"])].sort_values("standard_value")
    d2 = obs[(obs.year == 2024) & (obs.metric_code == "difficult_persons_employment") & obs.comparability_level.isin(["A", "B"])].sort_values("standard_value")
    fig, axes = plt.subplots(1, 2, figsize=(13, 5.4))
    for ax, d, title, color, unit in [
        (axes[0], d1, "城镇失业人员再就业（A/B）", TEAL, "万人"),
        (axes[1], d2, "就业困难人员就业（A/B）", BLUE, "万人"),
    ]:
        ax.barh(d["region"], d["standard_value"], color=color, height=0.65)
        ax.set_title(f"{title}\n样本 n={len(d)}，2024年", fontsize=11, loc="left")
        ax.set_xlabel(f"单位：{unit}", fontsize=9)
        ax.set_xlim(0, max(d["standard_value"]) * 1.16)
        ax.grid(axis="x", alpha=0.18)
        ax.tick_params(axis="y", labelsize=8)
        for i, (_, r) in enumerate(d.iterrows()):
            ax.text(r["standard_value"] + max(d["standard_value"]) * 0.01, i,
                    f"{r['standard_value']:.2f}", va="center", fontsize=7.5)
    footer(fig, "来源：data/raw/official_observations.csv；仅A/B级已核验记录；两指标覆盖省份不同，不能互相补值或相加；缺失不填0。")
    fig.tight_layout(rect=[0, 0.04, 1, 1])
    save(fig, filename)


def scatter_chart(obs):
    d = obs[(obs.year == 2024) & (obs.metric_code.isin(["new_urban_employment", "subsidized_vocational_training"])) & obs.comparability_level.isin(["A", "B"])]
    p = d.pivot_table(index="region", columns="metric_code", values="standard_value", aggfunc="first").dropna()
    x, y = "subsidized_vocational_training", "new_urban_employment"
    rho = p[x].rank().corr(p[y].rank())
    fig, ax = plt.subplots(figsize=(8.5, 6.2))
    ax.scatter(p[x], p[y], s=60, color=BLUE, alpha=0.85, edgecolor="white")
    for idx, row in p.iterrows():
        ax.annotate(idx, (row[x], row[y]), xytext=(5, 4), textcoords="offset points", fontsize=8)
    ax.set_xlabel("补贴性职业技能培训（万人次）", fontsize=10)
    ax.set_ylabel("城镇新增就业（万人）", fontsize=10)
    fig.text(0.01, 0.98, "培训供给与新增就业：探索性相关", fontsize=15, fontweight="bold", ha="left")
    fig.text(0.01, 0.94, f"2024年；A/B级；n={len(p)}；Spearman ρ={rho:.3f}（仅探索性，不能作因果解释）", fontsize=9, color="#5C6773", ha="left")
    ax.grid(alpha=0.18)
    footer(fig, "来源：data/raw/official_observations.csv；只使用A/B级记录；两指标同时非缺失的省份；缺失不插值。")
    fig.subplots_adjust(top=0.84)
    fig.tight_layout(rect=[0, 0.04, 1, 0.92])
    save(fig, "03_training_vs_new_employment", svg=True)


def labor_rights(obs):
    d = obs[(obs.year == 2024) & obs.metric_code.isin(["mediation_success_rate", "arbitration_case_closure_rate"]) & obs.comparability_level.isin(["A", "B"])]
    p = d.pivot_table(index="region", columns="metric_code", values="standard_value", aggfunc="first").sort_index()
    fig, ax = plt.subplots(figsize=(11, 5.5))
    w = 0.35
    y = range(len(p))
    ax.barh([i + w / 2 for i in y], p["mediation_success_rate"], height=w, color=BLUE, label="调解成功率")
    ax.barh([i - w / 2 for i in y], p["arbitration_case_closure_rate"], height=w, color=TEAL, label="仲裁结案率")
    ax.set_yticks(list(y))
    ax.set_yticklabels(p.index, fontsize=9)
    ax.set_xlabel("单位：%", fontsize=9)
    fig.text(0.01, 0.98, "劳动人事争议处理率（A/B级，2024年）", fontsize=15, fontweight="bold", ha="left")
    fig.text(0.01, 0.94, f"样本 n={len(p)}；调解成功率与仲裁结案率是流程结果，不代表权益保障总体水平", fontsize=9, color="#5C6773", ha="left")
    ax.grid(axis="x", alpha=0.18)
    ax.legend(fontsize=8, loc="lower right")
    footer(fig, "来源：data/raw/official_observations.csv；仅A/B级记录；空白表示该省未提供该指标或未通过比较资格；案件口径差异见 comparability_audit.md。")
    fig.tight_layout(rect=[0, 0.04, 1, 0.92])
    save(fig, "04_labor_rights_rates", svg=True)


def quality_chart(obs, audit):
    counts = audit.comparability_level.value_counts().reindex(["A", "B", "C"]).fillna(0).astype(int)
    verified = int(obs["is_verified"].sum())
    pending = int((~obs["is_verified"]).sum())
    fig, axes = plt.subplots(1, 2, figsize=(11, 4.8))
    axes[0].bar(["A", "B", "C"], counts.values, color=[BLUE, TEAL, ORANGE])
    axes[0].set_title("比较资格分级（逐条审计）", fontsize=12)
    axes[0].set_ylabel("记录数")
    for i, v in enumerate(counts.values):
        axes[0].text(i, v + 2, str(v), ha="center", fontsize=9)
    axes[0].text(0, -0.2, "A/B/C与核验状态是两个维度", transform=axes[0].transAxes, fontsize=8, color="#5C6773")
    axes[1].bar(["已核验", "待二次核验"], [verified, pending], color=[BLUE, ORANGE])
    axes[1].set_title(f"核验状态（总记录 {len(obs)}）", fontsize=12)
    axes[1].set_ylabel("记录数")
    for i, v in enumerate([verified, pending]):
        axes[1].text(i, v + 2, str(v), ha="center", fontsize=9)
    footer(fig, "来源：data/processed/observation_comparability_audit.csv 与 official_observations.csv；A/B/C不等于已核验/待核验。")
    fig.tight_layout(rect=[0, 0.04, 1, 1])
    save(fig, "06_data_quality", svg=True)


def year_chart(obs):
    y = obs.groupby("year").size().sort_index()
    fig, ax = plt.subplots(figsize=(7.5, 4.8))
    bars = ax.bar([str(i) for i in y.index], y.values, color=[ORANGE if i == 2023 else (RED if i == 2025 else BLUE) for i in y.index])
    ax.set_title("正式数据集各年份收录数量（2025年2条待二次核验）", fontsize=14, loc="left", fontweight="bold")
    ax.set_ylabel("记录数")
    for i, v in enumerate(y.values):
        suffix = "（待二次核验）" if y.index[i] == 2025 else ("（历史观察）" if y.index[i] == 2023 else "")
        ax.text(i, v + 2, f"{v}{suffix}", ha="center", fontsize=9)
    ax.legend(handles=[Patch(color=BLUE, label="已核验（2024）"), Patch(color=ORANGE, label="历史观察（2023）"), Patch(color=RED, label="待二次核验（2025）")], fontsize=8, frameon=False, loc="upper right")
    footer(fig, "2025年2条为待二次核验；2023年12条为浙江历史观察；年份数量不等于连续可比面板。")
    fig.tight_layout(rect=[0, 0.04, 1, 1])
    save(fig, "07_year_coverage")


def youth_charts(obs):
    for metric, name, unit, fn in [
        ("youth_internship_posts", "青年就业见习岗位（地方专题C级）", "万个", "05a_youth_posts"),
        ("youth_internship_participants", "青年就业见习人数（地方专题C级）", "万人", "05b_youth_participants"),
    ]:
        d = obs[(obs.year == 2024) & (obs.metric_code == metric)].dropna(subset=["standard_value"]).sort_values("standard_value")
        barh(d, "region", "standard_value", name, f"2024年；样本 n={len(d)}；岗位数/人数/人次口径不同，不能相加", fn, ORANGE, unit,
             "来源：official_observations.csv；均为C级地方专题记录。")
        # barh function writes only PNG; rename via direct save if SVG needed later.


def unemployment_chart(obs):
    d = obs[(obs.year == 2024) & (obs.metric_code == "urban_survey_unemployment_rate")].sort_values("standard_value")
    barh(d, "region", "standard_value", "2024年城镇调查失业率平均值", f"仅{len(d)}省有已核验记录；调查失业率不是登记失业率", "08_unemployment_2024", RED, "%",
         "来源：official_observations.csv；省级调查失业率，不可解释为全国水平；缺失不填0。", svg=True)


def map_chart(obs):
    gj = json.loads((ROOT / "data/reference/china_provinces.json").read_text(encoding="utf-8"))
    short = {
        "北京市": "北京", "天津市": "天津", "河北省": "河北", "山西省": "山西", "内蒙古自治区": "内蒙古",
        "辽宁省": "辽宁", "吉林省": "吉林", "黑龙江省": "黑龙江", "上海市": "上海", "江苏省": "江苏",
        "浙江省": "浙江", "安徽省": "安徽", "福建省": "福建", "江西省": "江西", "山东省": "山东",
        "河南省": "河南", "湖北省": "湖北", "湖南省": "湖南", "广东省": "广东", "广西壮族自治区": "广西",
        "海南省": "海南", "重庆市": "重庆", "四川省": "四川", "贵州省": "贵州", "云南省": "云南",
        "西藏自治区": "西藏", "陕西省": "陕西", "甘肃省": "甘肃", "青海省": "青海",
        "宁夏回族自治区": "宁夏", "新疆维吾尔自治区": "新疆",
    }
    d = obs[(obs.year == 2024) & (obs.metric_code == "new_urban_employment")]
    vals = {r["region"]: (float(r["standard_value"]), str(r["comparability_level"])) for _, r in d.iterrows()}
    all_x, all_y = [], []
    for f in gj["features"]:
        name = f["properties"].get("name")
        if name not in short:
            continue
        for lon, lat in _coords(f["geometry"]):
            all_x.append(lon); all_y.append(lat)
    minx, maxx, miny, maxy = min(all_x), max(all_x), min(all_y), max(all_y)
    fig, ax = plt.subplots(figsize=(10, 7.5))
    vmax = max([v for v, _ in vals.values()] or [1])
    for f in gj["features"]:
        name = f["properties"].get("name")
        if name not in short:
            continue
        key = short[name]
        if key not in vals:
            c = GRAY
        elif vals[key][1] == "C":
            c = ORANGE
        else:
            t = vals[key][0] / vmax
            c = (0.80 - 0.55 * t, 0.88 - 0.45 * t, 0.95 - 0.35 * t)
        for ring in _outer_rings(f["geometry"]):
            xs = [(lon - minx) / (maxx - minx) for lon, _ in ring]
            ys = [(lat - miny) / (maxy - miny) for _, lat in ring]
            ax.fill(xs, ys, color=c, edgecolor="white", linewidth=0.6)
        ctr = f["properties"].get("centroid") or f["properties"].get("center")
        if ctr and key in vals and key not in {"北京", "天津", "上海", "宁夏", "海南"}:
            ax.text((ctr[0] - minx) / (maxx - minx), (ctr[1] - miny) / (maxy - miny), key, ha="center", va="center", fontsize=7, color="#20262c")
    fig.text(0.01, 0.98, "2024年城镇新增就业省级分布", fontsize=15, fontweight="bold", ha="left")
    fig.text(0.01, 0.94, "A/B级19省主比较；C级河北、新疆；其余10省无2024正式观察（灰色，不填0）", fontsize=9, color="#5C6773", ha="left")
    ax.legend(handles=[Patch(color=BLUE, label="A/B 主比较（有数据）"), Patch(color=ORANGE, label="C 级（口径受限）"), Patch(color=GRAY, label="无2024正式观察")], loc="lower left", fontsize=8, frameon=False)
    ax.axis("off")
    footer(fig, "来源：official_observations.csv；底图：DataV公开GeoJSON；地图仅用于展示已核验观察。")
    fig.tight_layout(rect=[0, 0.04, 1, 0.92])
    save(fig, "09_china_new_employment_map")


def _coords(geom):
    t = geom.get("type")
    cs = geom.get("coordinates", [])
    if t == "Polygon":
        for ring in cs:
            for lon, lat in ring:
                yield lon, lat
    elif t == "MultiPolygon":
        for poly in cs:
            for ring in poly:
                for lon, lat in ring:
                    yield lon, lat


def _outer_rings(geom):
    if geom.get("type") == "Polygon":
        return geom.get("coordinates", [])[:1]
    if geom.get("type") == "MultiPolygon":
        return [poly[0] for poly in geom.get("coordinates", []) if poly]
    return []


def main():
    import sys
    print("Python", sys.version.split()[0], "| pandas", pd.__version__, "| matplotlib", matplotlib.__version__)
    obs, audit = load_data()
    new = obs[(obs.year == 2024) & (obs.metric_code == "new_urban_employment")].dropna(subset=["standard_value"])
    ab = new[new.comparability_level.isin(["A", "B"])].sort_values("standard_value")
    barh(ab, "region", "standard_value", "2024年城镇新增就业：19省A/B主比较", f"单位：万人；样本 n={len(ab)}；不是31省全国排名",
         "01_new_employment_2024", BLUE, "万人", "来源：official_observations.csv；C级省份、无数据省份不进入主排名；缺失不填0。", svg=True)
    std = pd.read_csv(PROC / "standardized_new_employment_2024.csv", encoding="utf-8-sig").dropna(subset=["per_10k_resident"]).sort_values("per_10k_resident")
    std["comparability_level"] = "A"
    barh(std, "region", "per_10k_resident", "每万名年末常住人口对应的城镇新增就业", f"仅{len(std)}省有已核验人口分母；不是就业率，也不是青年就业机会",
         "02_standardized_2024", TEAL, "人/万人", "来源：official_observations.csv + population_2024.csv；未核验人口分母的省份保留缺失。", svg=True)
    grouped_two_panels(obs, "03b_reemployment_difficult")
    scatter_chart(obs)
    labor_rights(obs)
    quality_chart(obs, audit)
    year_chart(obs)
    youth_charts(obs)
    unemployment_chart(obs)
    map_chart(obs)
    print("matplotlib charts written to", PNG)


if __name__ == "__main__":
    main()
