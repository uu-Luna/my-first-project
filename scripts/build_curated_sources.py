"""构建经过核对的 2024 年省级观察数据（原始层）。

数据只来自本次实际打开的官方网页/官方 PDF：
- 北京、上海、浙江：2024年省级国民经济和社会发展统计公报
- 辽宁、江苏、安徽、湖北、山东、四川、广东：2024年度人社事业发展统计公报

口径原则：
- 只记录原文能直接读出的数字；
- 对不能证明同口径的数字标记 comparison_eligible=false（保留作地方专题）；
- 不填补缺失省份。
"""

import csv
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / "data" / "raw"
REF = ROOT / "data" / "reference"
RAW.mkdir(parents=True, exist_ok=True)
REF.mkdir(parents=True, exist_ok=True)
(ROOT / "docs").mkdir(parents=True, exist_ok=True)
(ROOT / "data" / "staging").mkdir(parents=True, exist_ok=True)
(ROOT / "data" / "processed").mkdir(parents=True, exist_ok=True)

PROVINCES = [
    ("110000", "北京", "直辖市"), ("120000", "天津", "直辖市"), ("130000", "河北", "省"),
    ("140000", "山西", "省"), ("150000", "内蒙古", "自治区"), ("210000", "辽宁", "省"),
    ("220000", "吉林", "省"), ("230000", "黑龙江", "省"), ("310000", "上海", "直辖市"),
    ("320000", "江苏", "省"), ("330000", "浙江", "省"), ("340000", "安徽", "省"),
    ("350000", "福建", "省"), ("360000", "江西", "省"), ("370000", "山东", "省"),
    ("410000", "河南", "省"), ("420000", "湖北", "省"), ("430000", "湖南", "省"),
    ("440000", "广东", "省"), ("450000", "广西", "自治区"), ("460000", "海南", "省"),
    ("500000", "重庆", "直辖市"), ("510000", "四川", "省"), ("520000", "贵州", "省"),
    ("530000", "云南", "省"), ("540000", "西藏", "自治区"), ("610000", "陕西", "省"),
    ("620000", "甘肃", "省"), ("630000", "青海", "省"), ("640000", "宁夏", "自治区"),
    ("650000", "新疆", "自治区"),
]

SOURCES = {
    "beijing_stats": {
        "title": "北京市2024年国民经济和社会发展统计公报",
        "publisher": "北京市统计局 国家统计局北京调查总队",
        "url": "https://tjj.beijing.gov.cn/zxfbu/202503/t20250319_4038768.html",
        "date": "2025-03-20", "tier": 2,
    },
    "shanghai_stats": {
        "title": "2024年上海市国民经济和社会发展统计公报",
        "publisher": "上海市统计局 国家统计局上海调查总队",
        "url": "https://tjj.sh.gov.cn/tjgb/20250324/a7fe18c6d5c24d66bfca89c5bb4cdcfb.html",
        "date": "2025-03-25", "tier": 2,
    },
    "zhejiang_stats": {
        "title": "2024年浙江省国民经济和社会发展统计公报",
        "publisher": "浙江省统计局 国家统计局浙江调查总队",
        "url": "http://tjj.zj.gov.cn/art/2025/3/1/art_1229129205_5469690.html",
        "date": "2025-03-01", "tier": 2,
    },
    "zhejiang_hr": {
        "title": "2024年度浙江省人力资源和社会保障事业发展统计公报",
        "publisher": "浙江省人力资源和社会保障厅",
        "url": "https://zjjcmspublic.oss-cn-hangzhou-zwynet-d01-a.internet.cloud.zj.gov.cn/jcms_files/jcms1/web2758/site/attach/0/09bdfb68aec04b7e88146dae8a6421d9.pdf",
        "date": "2025", "tier": 2,
    },
    "jilin_hr": {
        "title": "2024年度吉林省人力资源和社会保障事业发展统计公报",
        "publisher": "吉林省人力资源和社会保障厅",
        "url": "https://hrss.jl.gov.cn/zh/ghtj/ghtj_85871/202507/t20250707_9274796.html",
        "date": "2025-07-07", "tier": 2,
    },
    "fujian_stats": {
        "title": "2024年福建省国民经济和社会发展统计公报",
        "publisher": "福建省统计局 国家统计局福建调查总队",
        "url": "https://tjj.fujian.gov.cn/xxgk/tjgb/202503/t20250313_6779048.htm",
        "date": "2025-03-14", "tier": 2,
    },
    "hunan_stats": {
        "title": "湖南省2024年国民经济和社会发展统计公报",
        "publisher": "湖南省统计局 国家统计局湖南调查总队",
        "url": "https://tjj.hunan.gov.cn/hntj/tjgz/mthntj/202504/t20250421_33649403.html",
        "date": "2025-03-24", "tier": 2,
    },
    "tianjin_hr": {
        "title": "2024年12月天津市人力资源和社会保障主要统计指标数据",
        "publisher": "天津市人力资源和社会保障局",
        "url": "https://hrss.tj.gov.cn/zhengwugongkai/zfxxgknew/fdzdgknrnew/tjxxnew/202503/t20250303_6871834.html",
        "date": "2025-03-03", "tier": 2,
    },
    "heilongjiang_hr": {
        "title": "2024年度黑龙江省人力资源和社会保障厅统计公报",
        "publisher": "黑龙江省人力资源和社会保障厅",
        "url": "https://hrss.hlj.gov.cn/hrss/c111780/202503/31819807/files/2024%E5%B9%B4%E5%BA%A6%E9%BB%91%E9%BE%99%E6%B1%9F%E7%9C%81%E4%BA%BA%E5%8A%9B%E8%B5%84%E6%BA%90%E5%92%8C%E7%A4%BE%E4%BC%9A%E4%BF%9D%E9%9A%9C%E5%8E%85%E7%BB%9F%E8%AE%A1%E5%85%AC%E6%8A%A5.pdf",
        "date": "2025", "tier": 2,
    },
    "jiangsu_hr": {
        "title": "2024年度江苏省人力资源和社会保障事业发展统计公报",
        "publisher": "江苏省人力资源和社会保障厅",
        "url": "http://jshrss.jiangsu.gov.cn/art/2025/7/1/art_79039_11592674.html",
        "date": "2025-07-01", "tier": 2,
    },
    "sichuan_hr": {
        "title": "2024年四川省人力资源和社会保障事业发展统计公报",
        "publisher": "四川省人力资源和社会保障厅",
        "url": "http://rst.sc.gov.cn/rst/ghtj/2025/7/21/f602d1c98d074309b3ffcfe7b40451e0.shtml",
        "date": "2025-07-21", "tier": 2,
    },
    "guangdong_hr": {
        "title": "2024年度广东省人力资源和社会保障事业发展统计公报",
        "publisher": "广东省人力资源和社会保障厅",
        "url": "https://www.gdgn.gov.cn/attachment/0/277/277920/3156005.pdf",
        "date": "2025", "tier": 2,
    },
    "liaoning_hr": {
        "title": "2024年度辽宁省人力资源和社会保障事业发展统计公报",
        "publisher": "辽宁省人力资源和社会保障厅 辽宁省统计局",
        "url": "https://rst.ln.gov.cn/rst/zxzx/gsgg/2025072509333012448/index.shtml",
        "date": "2025-07-25", "tier": 2,
    },
    "anhui_hr": {
        "title": "2024年度安徽省人力资源社会保障事业发展统计公报",
        "publisher": "安徽省人力资源和社会保障厅",
        "url": "https://hrss.ah.gov.cn/public/6595721/80770446.html",
        "date": "2025-07-08", "tier": 2,
    },
    "hubei_hr": {
        "title": "2024年度湖北省人力资源和社会保障事业统计公报",
        "publisher": "湖北省人力资源和社会保障厅",
        "url": "http://rst.hubei.gov.cn/zfxxgk/fdzdgknr/tjxx/2025/202508/t20250829_5758317.shtml",
        "date": "2025-08-29", "tier": 2,
    },
    "shandong_hr": {
        "title": "2024年度山东省人力资源和社会保障事业发展统计公报",
        "publisher": "山东省人力资源和社会保障厅",
        "url": "http://hrss.shandong.gov.cn/resource/srst/att/202507/0ecf0fa6-10d1-48ac-b011-aa59afbea29f.docx",
        "date": "2025", "tier": 2,
    },
    "shandong_stats": {
        "title": "2024年山东省国民经济和社会发展统计公报",
        "publisher": "山东省统计局 国家统计局山东调查总队",
        "url": "http://tjj.shandong.gov.cn/art/2025/3/5/art_6196_10316729.html",
        "date": "2025-03-05", "tier": 2,
    },
    "jiangsu_pop": {
        "title": "数字看江苏｜2024年全省人口8526万人，人口总量保持稳定",
        "publisher": "江苏省人民政府",
        "url": "https://www.js.gov.cn/art/2025/3/19/art_34153_11524455.html",
        "date": "2025-03-19", "tier": 2,
    },
    "hubei_stats": {
        "title": "湖北省2024年国民经济和社会发展统计公报",
        "publisher": "湖北省统计局",
        "url": "https://tjj.hubei.gov.cn/tjsj/tjgb/ndtjgb/qstjgb/202503/t20250321_5585085.shtml",
        "date": "2025-03-21", "tier": 2,
    },
    "nbs_2022": {
        "title": "中华人民共和国2022年国民经济和社会发展统计公报",
        "publisher": "国家统计局",
        "url": "https://www.stats.gov.cn/sj/zxfb/202302/t20230228_1919011.html",
        "date": "2023-02-28", "tier": 2,
    },
    "nbs_2024": {
        "title": "中华人民共和国2024年国民经济和社会发展统计公报",
        "publisher": "国家统计局",
        "url": "https://www.stats.gov.cn/sj/zxfb/202502/t20250228_1958817.html",
        "date": "2025-02-28", "tier": 2,
    },
}

# metric_code: (中文名, 标准单位, 是否允许跨省正式比较, 定义/备注)
METRICS = {
    "new_urban_employment": ("城镇新增就业人数", "万人", True, "年度累计；人社部门统计口径"),
    "reemployed_unemployed": ("城镇失业人员再就业人数", "万人", True, "年度累计；城镇失业人员"),
    "difficult_persons_employment": ("就业困难人员就业人数", "万人", True, "年度累计；就业困难人员"),
    "urban_survey_unemployment_rate": ("城镇调查失业率平均值", "%", True, "城镇调查失业率口径，不是登记失业率"),
    "subsidized_vocational_training": ("补贴性职业技能培训", "万人次", True, "政府补贴性职业技能培训人次；同一指标不同省份可能含创业培训"),
    "mediation_success_rate": ("劳动人事争议调解成功率", "%", True, "报告值；不同省份调解组织口径可能略有差异"),
    "arbitration_case_closure_rate": ("劳动人事争议仲裁结案率", "%", True, "报告值；仅表示结案效率"),
    "recovered_wages": ("追发工资等待遇金额", "亿元", True, "劳动保障监察执法追发金额，不是欠薪总额"),
    "labor_inspection_cases": ("查处劳动保障违法案件数", "万件", True, "劳动保障监察查处案件"),
    "arbitration_filing_cases": ("仲裁机构立案受理劳动人事争议案件", "万件", True, "只适用于仲裁立案口径"),
    "labor_dispute_cases_total": ("劳动人事争议案件合计", "万件", False, "多地为调解+仲裁合计，江苏/Sichuan等分开公布，不能直接比较"),
    "public_employment_service_orgs": ("公共就业和人才服务机构数量", "家", False, "辽宁为机构数，广东为窗口数，不可比较"),
    "public_employment_service_windows": ("公共就业和人才交流服务机构窗口", "个", False, "广东口径；地方特色"),
    "employment_stations": ("就业驿站数量", "个", False, "地方特色"),
    "zero_market": ("零工市场数量", "个", False, "地方特色"),
    "job_fairs": ("综合性招聘会", "场", False, "地方特色，含人力资源服务机构举办场次"),
    "job_vacancies_posted": ("发布对接岗位需求", "万个次", False, "地方特色，不是公共市场求职人数"),
    "youth_internship_posts": ("青年就业见习岗位", "万个", False, "岗位数，不是见习人数"),
    "youth_internship_participants": ("青年就业见习人数", "万人", False, "人数，不是岗位数"),
    "youth_internship_visits": ("青年就业见习人次", "万人次", False, "人次，不能与人数/岗位数混比"),
    "public_welfare_jobs": ("城乡公益性岗位", "万个", False, "地方特色"),
    "public_welfare_jobs_placed": ("公益性岗位上岗人数", "万人", False, "地方特色"),
    "graduated_2024_registered_unemployed": ("2024届离校未就业高校毕业生实名登记", "万人", False, "分母是实名登记未就业毕业生"),
    "graduated_2024_helped": ("2024届离校未就业高校毕业生帮扶就业", "万人", False, "地方特色"),
    "graduate_help_rate": ("2024届离校未就业高校毕业生帮扶就业率", "%", False, "不是全体高校毕业生就业率"),
    "long_term_unemployed_youth_helped": ("长期失业青年实现就业创业", "人", False, "地方特色"),
    "signed_labor_contracts_retroactive": ("督促补签劳动合同人数", "万人", False, "地方特色"),
    "zero_employment_family_dynamic_zero": ("零就业家庭动态清零", "是/否", False, "文本型地方特色指标"),
    "public_market_demand_persons": ("公共市场求职/需求人数", "万人次", False, "重点调查，不代表全社会；具体口径需逐省核对"),
}

# (province, metric_code, raw_value, raw_unit)
OBS = [
    # 北京
    ("北京", "new_urban_employment", 29.9, "万人"),
    ("北京", "urban_survey_unemployment_rate", 4.1, "%"),
    ("北京", "year_end_resident_population", 2183.2, "万人"),
    # 上海
    ("上海", "new_urban_employment", 62.17, "万人"),
    ("上海", "difficult_persons_employment", 76677, "人"),
    ("上海", "urban_survey_unemployment_rate", 4.2, "%"),
    ("上海", "year_end_resident_population", 2480.26, "万人"),
    ("上海", "subsidized_vocational_training", 87.14, "万人次"),
    ("上海", "long_term_unemployed_youth_helped", 15819, "人"),
    # 浙江（人社公报；人口仍用统计公报）
    ("浙江", "new_urban_employment", 118.33, "万人"),
    ("浙江", "reemployed_unemployed", 37.31, "万人"),
    ("浙江", "difficult_persons_employment", 8.52, "万人"),
    ("浙江", "urban_survey_unemployment_rate", 4.5, "%"),
    ("浙江", "zero_job_positions", 208.37, "万个"),
    ("浙江", "zero_job_service_entities", 13.45, "万家"),
    ("浙江", "zero_job_helped", 27.76, "万人次"),
    ("浙江", "key_group_identified", 125, "万人"),
    ("浙江", "key_group_helped", 100, "万人"),
    ("浙江", "youth_internship_posts", 12.01, "万个"),
    ("浙江", "public_hr_service_orgs", 11849, "家"),
    ("浙江", "hr_service_person_times", 2273.46, "万人次"),
    ("浙江", "skilled_talent_total", 1332.5, "万人"),
    ("浙江", "new_skilled_talent", 86.9, "万人"),
    ("浙江", "new_high_skilled_talent", 39, "万人"),
    ("浙江", "vocational_training_total", 174, "万人次"),
    ("浙江", "wage_arrears_platform_clues", 20.04, "万条"),
    ("浙江", "recovered_wages", 26.94, "亿元"),
    ("浙江", "workers_paid_wages", 19.68, "万人"),
    ("浙江", "wage_arrears_dynamic_resolution_rate", 97, "%"),
    ("浙江", "mediation_success_rate", 81, "%"),
    ("浙江", "arbitration_case_closure_rate", 96.95, "%"),
    # 吉林（2024年度人社统计公报）
    ("吉林", "new_urban_employment", 23.35, "万人"),
    ("吉林", "reemployed_unemployed", 8.88, "万人"),
    ("吉林", "difficult_persons_employment", 7.78, "万人"),
    ("吉林", "subsidized_vocational_training", 21.37, "万人次"),
    ("吉林", "job_fairs", 6987, "场"),
    ("吉林", "arbitration_filing_cases", 11562, "件"),
    ("吉林", "arbitration_cases_closed", 11260, "件"),
    ("吉林", "arbitration_case_closure_rate", 94.56, "%"),
    ("吉林", "mediation_success_rate", 63.44, "%"),
    ("吉林", "recovered_wages", 2.85, "亿元"),
    ("吉林", "workers_paid_wages", 1.32, "万人"),
    ("吉林", "unpaid_wages_cases", 1320, "件"),
    # 福建（2024年统计公报）
    ("福建", "new_urban_employment", 53.1, "万人"),
    ("福建", "reemployed_unemployed", 14.3, "万人"),
    # 湖南（2024年统计公报）
    ("湖南", "new_urban_employment", 79.8, "万人"),
    # 天津（2024年12月主要统计指标，快报数）
    ("天津", "new_urban_employment", 36.81, "万人"),
    # 黑龙江（2024年度人社统计公报）
    ("黑龙江", "new_urban_employment", 37.7, "万人"),
    ("黑龙江", "reemployed_unemployed", 27.2, "万人"),
    ("黑龙江", "difficult_persons_employment", 8.9, "万人"),
    ("黑龙江", "subsidized_vocational_training", 24.4, "万人次"),
    ("黑龙江", "registered_recruitment_persons", 195.9, "万人"),
    ("黑龙江", "registered_job_seekers_persons", 154.1, "万人"),
    ("黑龙江", "graduated_2024_registered_unemployed", 6.42, "万人"),
    ("黑龙江", "graduated_2024_helped", 5.13, "万人"),
    # 辽宁
    ("辽宁", "new_urban_employment", 48.6, "万人"),
    ("辽宁", "reemployed_unemployed", 42.5, "万人"),
    ("辽宁", "difficult_persons_employment", 9.8, "万人"),
    ("辽宁", "public_employment_service_orgs", 119, "家"),
    ("辽宁", "job_fairs", 9400, "场"),
    ("辽宁", "job_vacancies_posted", 60, "万个次"),
    ("辽宁", "subsidized_vocational_training", 23.7, "万人次"),
    ("辽宁", "youth_internship_posts", 3.2, "万个"),
    ("辽宁", "labor_dispute_cases_total", 7.1, "万件"),
    ("辽宁", "mediation_success_rate", 73.9, "%"),
    ("辽宁", "arbitration_case_closure_rate", 97.8, "%"),
    ("辽宁", "labor_inspection_cases", 1.3, "万件"),
    ("辽宁", "recovered_wages", 8.2, "亿元"),
    ("辽宁", "signed_labor_contracts_retroactive", 3937, "人"),
    # 江苏
    ("江苏", "new_urban_employment", 143.02, "万人"),
    ("江苏", "reemployed_unemployed", 75.06, "万人"),
    ("江苏", "difficult_persons_employment", 18.19, "万人"),
    ("江苏", "public_employment_service_orgs", 114, "家"),
    ("江苏", "youth_internship_participants", 6.75, "万人"),
    ("江苏", "subsidized_vocational_training", 80.96, "万人次"),
    ("江苏", "arbitration_filing_cases", 12.26, "万件"),
    ("江苏", "arbitration_case_closure_rate", 97.77, "%"),
    ("江苏", "mediation_success_rate", 87.1, "%"),
    ("江苏", "labor_inspection_cases", 1.64, "万件"),
    ("江苏", "recovered_wages", 9.81, "亿元"),
    ("江苏", "signed_labor_contracts_retroactive", 1.84, "万人"),
    ("江苏", "year_end_resident_population", 8526, "万人"),
    # 安徽
    ("安徽", "new_urban_employment", 75.95, "万人"),
    ("安徽", "reemployed_unemployed", 27.91, "万人"),
    ("安徽", "difficult_persons_employment", 5.14, "万人"),
    ("安徽", "youth_internship_visits", 3.91, "万人次"),
    ("安徽", "subsidized_vocational_training", 86.41, "万人次"),
    ("安徽", "labor_dispute_cases_total", 72617, "件"),
    ("安徽", "mediation_success_rate", 81.36, "%"),
    ("安徽", "arbitration_case_closure_rate", 99.56, "%"),
    ("安徽", "recovered_wages", 4.6, "亿元"),
    ("安徽", "unpaid_wages_cases", 1.6, "万件"),
    ("安徽", "workers_paid_wages", 5.1, "万人"),
    ("安徽", "wage_arrears_platform_clues", 9.7, "万件"),
    # 湖北
    ("湖北", "new_urban_employment", 93.49, "万人"),
    ("湖北", "urban_survey_unemployment_rate", 5.3, "%"),
    ("湖北", "year_end_resident_population", 5834, "万人"),
    ("湖北", "subsidized_vocational_training", 73.4, "万人次"),
    ("湖北", "labor_dispute_cases_total", 12.5, "万件"),
    ("湖北", "labor_dispute_workers_involved", 13.02, "万人"),
    ("湖北", "arbitration_cases_closed", 5.42, "万件"),
    ("湖北", "arbitration_case_closure_rate", 98.67, "%"),
    ("湖北", "labor_inspection_cases", 1.49, "万件"),
    ("湖北", "recovered_wages", 12.12, "亿元"),
    ("湖北", "workers_paid_wages", 9.44, "万人"),
    # 山东
    ("山东", "new_urban_employment", 124.5, "万人"),
    ("山东", "reemployed_unemployed", 59.9, "万人"),
    ("山东", "difficult_persons_employment", 9.1, "万人"),
    ("山东", "youth_internship_posts", 16.8, "万个"),
    ("山东", "subsidized_vocational_training", 48.1, "万人次"),
    ("山东", "public_welfare_jobs", 14, "万个"),
    ("山东", "public_welfare_jobs_placed", 15.1, "万人"),
    ("山东", "labor_dispute_cases_total", 21.9, "万件"),
    ("山东", "workers_involved", 22.9, "万人"),
    ("山东", "mediation_success_rate", 83.2, "%"),
    ("山东", "arbitration_case_closure_rate", 99.4, "%"),
    ("山东", "labor_inspection_cases", 3.5, "万件"),
    ("山东", "recovered_wages", 5.32, "亿元"),
    ("山东", "year_end_resident_population", 10080.17, "万人"),
    # 四川
    ("四川", "new_urban_employment", 106.04, "万人"),
    ("四川", "reemployed_unemployed", 30.18, "万人"),
    ("四川", "difficult_persons_employment", 8.47, "万人"),
    ("四川", "urban_survey_unemployment_rate", 5.3, "%"),
    ("四川", "graduated_2024_registered_unemployed", 12.89, "万人"),
    ("四川", "graduated_2024_helped", 12.28, "万人"),
    ("四川", "graduate_help_rate", 95.2, "%"),
    ("四川", "youth_internship_participants", 2.52, "万人"),
    ("四川", "subsidized_vocational_training", 56.83, "万人次"),
    ("四川", "mediation_success_rate", 67.2, "%"),
    ("四川", "arbitration_filing_cases", 10.82, "万件"),
    ("四川", "arbitration_case_closure_rate", 96.6, "%"),
    ("四川", "labor_inspection_cases", 1.26, "万件"),
    ("四川", "recovered_wages", 12.30, "亿元"),
    # 广东
    ("广东", "new_urban_employment", 143.56, "万人"),
    ("广东", "reemployed_unemployed", 52.64, "万人"),
    ("广东", "difficult_persons_employment", 9.59, "万人"),
    ("广东", "public_employment_service_windows", 16315, "个"),
    ("广东", "employment_stations", 1050, "个"),
    ("广东", "zero_market", 307, "个"),
    ("广东", "subsidized_vocational_training", 56.6, "万人次"),
    ("广东", "labor_dispute_cases_total", 95.96, "万件"),
    ("广东", "labor_dispute_workers_involved", 135.17, "万人"),
    ("广东", "mediation_success_rate", 84.16, "%"),
    ("广东", "arbitration_case_closure_rate", 98.32, "%"),
    ("广东", "labor_inspection_cases", 11482, "件"),
    ("广东", "recovered_wages", 11.48, "亿元"),
    ("广东", "signed_labor_contracts_retroactive", 0.42, "万人"),
]

# 每个省份的核心就业/劳动关系数字的原文出处（供审计）
QUOTES = {
    "北京": {
        "new_urban_employment": "全年城镇新增就业29.9万人，比上年多增加1.8万人。城镇调查失业率均值为4.1%。",
        "urban_survey_unemployment_rate": "全年城镇新增就业29.9万人，比上年多增加1.8万人。城镇调查失业率均值为4.1%。",
        "year_end_resident_population": "年末全市常住人口2183.2万人，比上年末减少2.6万人。",
    },
    "上海": {
        "new_urban_employment": "全年城镇新增就业人数62.17万人，全年帮助就业困难人员实现就业76677人。",
        "difficult_persons_employment": "全年城镇新增就业人数62.17万人，全年帮助就业困难人员实现就业76677人。",
        "urban_survey_unemployment_rate": "全年城镇调查失业率平均为4.2%。",
        "year_end_resident_population": "至年末，全市常住人口为2480.26万人。",
        "subsidized_vocational_training": "全年共完成补贴性职业技能培训87.14万人次。",
        "long_term_unemployed_youth_helped": "帮助15819名长期失业青年实现就业创业。",
    },
    "浙江": {
        "new_urban_employment": "全年城镇新增就业118.3万人。帮扶困难人员就业8.5万人。城镇调查失业率平均值为4.5%。",
        "difficult_persons_employment": "帮扶困难人员就业8.5万人。",
        "urban_survey_unemployment_rate": "城镇调查失业率平均值为4.5%。",
        "year_end_resident_population": "年末全省常住人口6670万人。",
    },
    "辽宁": {
        "new_urban_employment": "年末全省城镇新增就业48.6万人，城镇失业人员再就业42.5万人，就业困难人员就业9.8万人。",
        "reemployed_unemployed": "城镇失业人员再就业42.5万人。",
        "difficult_persons_employment": "就业困难人员就业9.8万人。",
        "public_employment_service_orgs": "年末全省拥有公共就业和人才服务机构119家。",
        "job_fairs": "举办综合性招聘会9400场，发布对接岗位需求60万个次。",
        "job_vacancies_posted": "发布对接岗位需求60万个次。",
        "subsidized_vocational_training": "全省开展补贴性职业技能培训23.7万人次。",
        "youth_internship_posts": "开发青年就业见习岗位3.2万个。",
        "labor_dispute_cases_total": "全年全省各级劳动人事争议调解组织和仲裁机构共办理劳动人事争议案件7.1万件。",
        "mediation_success_rate": "全年劳动人事争议调解成功率73.9%，仲裁结案率97.8%。",
        "arbitration_case_closure_rate": "仲裁结案率97.8%。",
        "labor_inspection_cases": "查处各类劳动保障违法案件1.3万件。",
        "recovered_wages": "为5.0万名劳动者追偿工资等待遇8.2亿元。",
        "signed_labor_contracts_retroactive": "督促用人单位为3937名劳动者补签劳动合同。",
    },
    "江苏": {
        "new_urban_employment": "全年城镇新增就业143.02万人，城镇登记失业人数81.1万人。",
        "reemployed_unemployed": "帮助城镇失业人员就业75.06万人，就业困难人员就业18.19万人。",
        "difficult_persons_employment": "帮助城镇失业人员就业75.06万人，就业困难人员就业18.19万人。",
        "public_employment_service_orgs": "年末全省人力资源服务机构6752家，其中公共人力资源服务机构114家。",
        "youth_internship_participants": "组织青年（含高校毕业生）参加就业见习6.75万人。",
        "subsidized_vocational_training": "开展补贴性职业技能培训80.96万人次。",
        "arbitration_filing_cases": "各级劳动人事争议仲裁机构接处劳动人事争议20.73万件，其中立案受理12.26万件，结案率97.77%。",
        "arbitration_case_closure_rate": "结案率97.77%。",
        "mediation_success_rate": "各类调解组织调处案件33.2万件，调解成功率87.1%。",
        "labor_inspection_cases": "各级劳动保障监察机构主动监察用人单位8.34万户，立案查处违法案件1.64万件。",
        "recovered_wages": "为15.39万劳动者追发工资等待遇9.81亿元。",
        "signed_labor_contracts_retroactive": "为1.84万劳动者补签劳动合同。",
        "year_end_resident_population": "数字看江苏：2024年全省人口8526万人。",
    },
    "安徽": {
        "new_urban_employment": "全年城镇新增就业75.95万人；城镇失业人员再就业27.91万人，就业困难人员就业5.14万人。",
        "reemployed_unemployed": "城镇失业人员再就业27.91万人。",
        "difficult_persons_employment": "就业困难人员就业5.14万人。",
        "youth_internship_visits": "安排青年见习3.91万人次。",
        "subsidized_vocational_training": "全年开展补贴性职业技能培训86.41万人次。",
        "labor_dispute_cases_total": "全省各级劳动人事争议调解仲裁机构共办理劳动人事争议案件72617件。",
        "mediation_success_rate": "办结争议案件70402件，调解成功率81.36%，仲裁结案率99.56%。",
        "arbitration_case_closure_rate": "仲裁结案率99.56%。",
        "recovered_wages": "查处欠薪案件1.6万件，保障5.1万名劳动者及时拿到工资4.6亿元。",
        "unpaid_wages_cases": "查处欠薪案件1.6万件。",
        "workers_paid_wages": "保障5.1万名劳动者及时拿到工资4.6亿元。",
        "wage_arrears_platform_clues": "接收全国欠薪平台线索9.7万件，动态办结率100%。",
    },
    "湖北": {
        "new_urban_employment": "全年城镇新增就业93.49万人，全省农村劳动力转移就业1362.79万人。",
        "urban_survey_unemployment_rate": "全省城镇调查失业率平均值为5.3%。",
        "year_end_resident_population": "年末全省常住人口5834万人。",
        "subsidized_vocational_training": "全年全省人力资源社会保障部门共组织开展城乡各类补贴性职业技能培训73.4万人次。",
        "labor_dispute_cases_total": "全年受理劳动人事争议案件12.5万件，共涉及劳动者13.02万人。",
        "labor_dispute_workers_involved": "全年受理劳动人事争议案件12.5万件，共涉及劳动者13.02万人。",
        "arbitration_cases_closed": "当期仲裁审结案件5.42万件，结案率为98.67%。",
        "arbitration_case_closure_rate": "结案率为98.67%。",
        "labor_inspection_cases": "通过立案和协调方式办结涉及劳动保障违法行为的举报投诉案件1.49万件。",
        "recovered_wages": "帮助9.44万名劳动者追发工资等待遇12.12亿元。",
        "workers_paid_wages": "帮助9.44万名劳动者追发工资等待遇12.12亿元。",
    },
    "山东": {
        "new_urban_employment": "全年城镇新增就业124.5万人，失业人员实现再就业59.9万人，就业困难人员就业9.1万人。",
        "reemployed_unemployed": "失业人员实现再就业59.9万人。",
        "difficult_persons_employment": "就业困难人员就业9.1万人。",
        "youth_internship_posts": "全年开发高校毕业生就业见习岗位超16.8万个。",
        "subsidized_vocational_training": "全年组织开展补贴性职业技能培训48.1万人次。",
        "public_welfare_jobs": "全年开发城乡公益性岗位14万个，上岗15.1万人。",
        "public_welfare_jobs_placed": "全年开发城乡公益性岗位14万个，上岗15.1万人。",
        "labor_dispute_cases_total": "全年各级调解仲裁机构受理劳动人事争议案件21.9万件，涉及劳动者22.9万人。",
        "workers_involved": "涉及劳动者22.9万人。",
        "mediation_success_rate": "劳动人事争议调解成功率83.2%，仲裁结案率99.4%。",
        "arbitration_case_closure_rate": "仲裁结案率99.4%。",
        "labor_inspection_cases": "查处各类劳动保障违法案件3.5万件。",
        "recovered_wages": "为8.29万名劳动者追发工资等待遇5.32亿元。",
        "year_end_resident_population": "年末常住人口10080.17万人。其中16-59岁人口占57.39%。",
    },
    "四川": {
        "new_urban_employment": "全年城镇新增就业106.04万人，比上年增加2.02万人；城镇失业人员再就业30.18万人；就业困难人员就业8.47万人。",
        "reemployed_unemployed": "城镇失业人员再就业30.18万人。",
        "difficult_persons_employment": "就业困难人员就业8.47万人。",
        "urban_survey_unemployment_rate": "全年城镇调查失业率平均值为5.3%。",
        "year_end_resident_population": "年末全省常住人口8368万人。",
        "graduated_2024_registered_unemployed": "实名登记2024届离校未就业高校毕业生12.89万人，帮助实现就业创业12.28万人，占登记总数的95.2%。",
        "graduated_2024_helped": "帮助实现就业创业12.28万人。",
        "graduate_help_rate": "帮助实现就业创业12.28万人，占登记总数的95.2%。",
        "youth_internship_participants": "组织2.52万名高校毕业生等青年参加就业见习。",
        "subsidized_vocational_training": "全年开展政府补贴类培训56.83万人次。",
        "mediation_success_rate": "调解成功率67.2%。",
        "arbitration_filing_cases": "各级仲裁机构共立案受理争议案件10.82万件，涉及劳动者11.25万人。",
        "arbitration_case_closure_rate": "仲裁结案率96.6%。",
        "labor_inspection_cases": "累计查处各类劳动保障监察案件1.26万件。",
        "recovered_wages": "为11.95万名劳动者追发工资等待遇12.30亿元。",
    },
    "广东": {
        "new_urban_employment": "全年全省城镇新增就业143.56万人，城镇失业人员再就业52.64万人，就业困难人员实现就业9.59万人。",
        "reemployed_unemployed": "城镇失业人员再就业52.64万人。",
        "difficult_persons_employment": "就业困难人员实现就业9.59万人。",
        "public_employment_service_windows": "年末全省共有公共就业和人才交流服务机构（窗口）16315个。",
        "employment_stations": "年末全省共建成各类就业驿站1050个。",
        "zero_market": "纳入名录的零工市场307个。",
        "subsidized_vocational_training": "开展补贴性职业技能培训56.6万人次。",
        "labor_dispute_cases_total": "全年全省各级劳动人事争议调解组织和仲裁机构共办理劳动人事争议案件95.96万件，涉及劳动者135.17万人。",
        "labor_dispute_workers_involved": "涉及劳动者135.17万人。",
        "mediation_success_rate": "全年劳动人事争议调解成功率84.16%，仲裁结案率98.32%。",
        "arbitration_case_closure_rate": "仲裁结案率98.32%。",
        "labor_inspection_cases": "查处各类劳动保障违法案件11482件。",
        "recovered_wages": "为8.59万名劳动者追发工资等待遇11.48亿元。",
        "signed_labor_contracts_retroactive": "督促用人单位与0.42万名劳动者补签劳动合同。",
    },
}

# 来源分配：人口与就业来源需要区分
QUOTES.update({
    "浙江": {
        "new_urban_employment": "全年城镇新增就业118.33万人，帮扶失业人员再就业37.31万人，帮扶就业困难人员就业8.52万人。城镇调查失业率平均值4.5%。",
        "reemployed_unemployed": "帮扶失业人员再就业37.31万人。",
        "difficult_persons_employment": "帮扶就业困难人员就业8.52万人。",
        "urban_survey_unemployment_rate": "城镇调查失业率平均值4.5%。",
        "zero_job_positions": "共为13.45万家用工主体归集发布各类零工岗位208.37万个，帮助27.76万人次实现就业。",
        "zero_job_service_entities": "共为13.45万家用工主体归集发布各类零工岗位208.37万个。",
        "zero_job_helped": "帮助27.76万人次实现就业。",
        "key_group_identified": "全年累计认定重点群体125万人，帮扶100万人实现就业。",
        "key_group_helped": "帮扶100万人实现就业。",
        "youth_internship_posts": "开发青年就业见习岗位12.01万个（以原文位置为准）。",
        "public_hr_service_orgs": "全省人力资源服务机构11849家。",
        "hr_service_person_times": "全年服务2273.46万人次。",
        "skilled_talent_total": "全省技能人才总量1332.5万人。",
        "new_skilled_talent": "新增技能人才86.9万人。",
        "new_high_skilled_talent": "新增高技能人才39万人。",
        "vocational_training_total": "全年开展职业技能培训174万人次。",
        "wage_arrears_platform_clues": "共接收处置国家根治欠薪线索反映平台线索20.04万条。",
        "recovered_wages": "为19.68万名劳动者追讨工资等待遇26.94亿元。",
        "workers_paid_wages": "为19.68万名劳动者追讨工资等待遇26.94亿元。",
        "wage_arrears_dynamic_resolution_rate": "全年欠薪线索动态化解率97%。",
        "mediation_success_rate": "全年劳动争议调解成功率81%。",
        "arbitration_case_closure_rate": "仲裁结案率96.95%。",
    },
    "天津": {
        "new_urban_employment": "2024年12月天津市人力资源和社会保障主要统计指标数据：城镇新增就业人数36.81万人（快报数）。",
    },
    "黑龙江": {
        "new_urban_employment": "2024年，全省城镇新增就业37.7万人，城镇失业人员再就业27.2万人，就业困难人员就业8.9万人。",
        "reemployed_unemployed": "城镇失业人员再就业27.2万人。",
        "difficult_persons_employment": "就业困难人员就业8.9万人。",
        "subsidized_vocational_training": "全省开展补贴性职业技能培训24.4万人次。",
        "registered_recruitment_persons": "各类用人单位通过公共就业和人才服务机构登记招聘195.9万人，劳动者登记求职154.1万人。",
        "registered_job_seekers_persons": "劳动者登记求职154.1万人。",
        "graduated_2024_registered_unemployed": "实名制登记离校未就业高校毕业生6.42万人，帮扶实现就业5.13万人。",
        "graduated_2024_helped": "帮扶实现就业5.13万人。",
    },
})

QUOTES.update({
    "吉林": {
        "new_urban_employment": "年末全省城镇新增就业23.35万人，城镇失业人员实现再就业8.88万人，就业困难人员实现就业7.78万人。",
        "reemployed_unemployed": "城镇失业人员实现再就业8.88万人。",
        "difficult_persons_employment": "就业困难人员实现就业7.78万人。",
        "subsidized_vocational_training": "全年共组织补贴性职业技能培训21.37万人次。",
        "job_fairs": "累计举办招聘会6987场，为12.4万户用人单位提供服务。",
        "arbitration_filing_cases": "年末全省各级仲裁机构共受理劳动人事争议案件11562件（不含上年度未结案件346件）。",
        "arbitration_cases_closed": "审结案件11260件。",
        "arbitration_case_closure_rate": "劳动人事争议仲裁结案率94.56%。",
        "mediation_success_rate": "劳动人事争议调解成功率63.44%。",
        "recovered_wages": "通过立案和协调处置欠薪问题1320件，为1.32万名劳动者追发工资2.85亿元。",
        "workers_paid_wages": "为1.32万名劳动者追发工资2.85亿元。",
        "unpaid_wages_cases": "通过立案和协调处置欠薪问题1320件。",
    },
    "福建": {
        "new_urban_employment": "全年城镇新增就业53.1万人。失业人员实现再就业14.3万人。",
        "reemployed_unemployed": "失业人员实现再就业14.3万人。",
    },
    "湖南": {
        "new_urban_employment": "全年城镇新增就业人员79.8万人。",
    },
})

SOURCE_BY_PROVINCE = {
    "北京": "beijing_stats", "上海": "shanghai_stats", "浙江": "zhejiang_hr",
    "天津": "tianjin_hr", "黑龙江": "heilongjiang_hr", "吉林": "jilin_hr",
    "福建": "fujian_stats", "湖南": "hunan_stats",
    "辽宁": "liaoning_hr", "江苏": "jiangsu_hr", "安徽": "anhui_hr",
    "湖北": "hubei_hr", "山东": "shandong_hr", "四川": "sichuan_hr", "广东": "guangdong_hr",
}

SPECIAL_FIELDS = {
    "year_end_resident_population": ("beijing_stats", "shanghai_stats", "zhejiang_stats", "jiangsu_pop", "shandong_stats", "hubei_stats"),
}

# 同一指标代码下，个别省份原文口径不同 -> 明确降级为不可比
OVERRIDES = {
    ("湖北", "labor_inspection_cases"): (False, "原文为办结涉及劳动保障违法举报投诉案件，非全部查处违法案件"),
    ("安徽", "recovered_wages"): (False, "原文为欠薪案件追回工资，口径窄于一般追发工资待遇"),
}


def source_for(province: str, metric: str) -> str:
    if metric == "year_end_resident_population":
        mapping = {"北京": "beijing_stats", "上海": "shanghai_stats", "浙江": "zhejiang_stats",
                   "江苏": "jiangsu_pop", "山东": "shandong_stats", "湖北": "hubei_stats",
                   "四川": "sichuan_hr", "广东": "guangdong_hr", "辽宁": "liaoning_hr", "安徽": "anhui_hr"}
        return mapping.get(province, SOURCE_BY_PROVINCE.get(province, "unknown"))
    return SOURCE_BY_PROVINCE.get(province, "unknown")

# 单位换算：把原始值转换成标准单位
UNIT_TO_STANDARD = {
    ("人", "万人"): 0.0001,
    ("人", "万人"): 0.0001,
    ("万人", "万人"): 1.0,
    ("万个", "万个"): 1.0,
    ("万人次", "万人次"): 1.0,
    ("万件", "万件"): 1.0,
    ("件", "万件"): 0.0001,
    ("%", "%"): 1.0,
    ("亿元", "亿元"): 1.0,
    ("場", "场"): 1.0,
    ("场", "场"): 1.0,
    ("家", "家"): 1.0,
    ("个", "个"): 1.0,
    ("万人次", "万人次"): 1.0,
    ("个", "个"): 1.0,
}

# 手动补充到 METRICS 的地方指标
EXTRA_METRICS = {
    "year_end_resident_population": ("年末常住人口", "万人", False, "人口分母参考指标；不作为就业治理绩效"),
    "labor_dispute_workers_involved": ("劳动人事争议涉及劳动者人数", "万人", False, "地方口径"),
    "workers_paid_wages": ("追发工资涉及劳动者人数", "万人", False, "地方口径"),
    "unpaid_wages_cases": ("查处欠薪案件数", "万件", False, "地方特色，非全部劳动保障监察案件"),
    "wage_arrears_platform_clues": ("全国欠薪平台线索", "万件", False, "线索不等于确认欠薪案件"),
    "long_term_unemployed_youth_helped": ("长期失业青年实现就业创业", "人", False, "地方特色"),
    "public_welfare_jobs": ("城乡公益性岗位", "万个", False, "地方特色"),
    "public_welfare_jobs_placed": ("公益性岗位上岗人数", "万人", False, "地方特色"),
    "graduated_2024_registered_unemployed": ("2024届离校未就业高校毕业生实名登记", "万人", False, "分母是登记未就业毕业生"),
    "graduated_2024_helped": ("2024届离校未就业高校毕业生帮扶就业", "万人", False, "地方特色"),
    "graduate_help_rate": ("2024届离校未就业高校毕业生帮扶就业率", "%", False, "不是全体高校毕业生就业率"),
    "youth_internship_visits": ("青年就业见习人次", "万人次", False, "人次，不能与人数/岗位数混比"),
    "arbitration_cases_closed": ("仲裁审结案件", "万件", False, "地方口径"),
    "workers_involved": ("劳动人事争议涉及劳动者人数", "万人", False, "地方口径"),
}
METRICS.update(EXTRA_METRICS)
METRICS.update({
    "zero_job_positions": ("浙里就业服务站点归集零工岗位", "万个", False, "地方特色；岗位归集数，不是实际就业人数"),
    "zero_job_service_entities": ("零工服务归集用工主体", "万家", False, "地方特色"),
    "zero_job_helped": ("零工服务帮助就业", "万人次", False, "地方特色；人次"),
    "key_group_identified": ("重点群体认定", "万人", False, "地方特色"),
    "key_group_helped": ("重点群体帮扶就业", "万人", False, "地方特色"),
    "public_hr_service_orgs": ("人力资源服务机构", "家", False, "地方口径；与公共就业服务机构不同"),
    "hr_service_person_times": ("人力资源服务人数", "万人次", False, "地方特色"),
    "skilled_talent_total": ("技能人才总量", "万人", False, "地方特色"),
    "new_skilled_talent": ("新增技能人才", "万人", False, "地方特色"),
    "new_high_skilled_talent": ("新增高技能人才", "万人", False, "地方特色"),
    "vocational_training_total": ("职业技能培训（全口径）", "万人次", False, "不等于补贴性培训；地方口径"),
    "wage_arrears_dynamic_resolution_rate": ("欠薪线索动态化解率", "%", False, "地方特色"),
    "registered_recruitment_persons": ("公共就业和人才服务机构登记招聘", "万人", False, "登记招聘人数，不是全社会岗位需求"),
    "registered_job_seekers_persons": ("公共就业和人才服务机构登记求职", "万人", False, "重点调查/登记口径"),
    "wage_arrears_platform_clues": ("全国欠薪平台线索", "万条", False, "线索不等于确认欠薪案件；原文单位可能写万件"),
    "job_to_seeker_ratio": ("求人倍率", "倍", False, "公共就业服务市场供求重点调查指标；分子分母必须同口径；不代表全社会岗位/求职比"),
    "registered_unemployment_rate": ("城镇登记失业率", "%", False, "登记失业率，不是城镇调查失业率"),
    "public_market_job_seekers": ("公共就业服务市场登记求职人数", "万人次", False, "公共就业服务机构重点调查/登记口径"),
})
UNIT_TO_STANDARD[("万件", "万条")] = 1.0

out = RAW / "official_observations.csv"
cols = ["region", "year", "metric_code", "raw_value", "raw_unit", "standard_value", "standard_unit",
        "source_id", "source_title", "source_url", "source_tier", "publisher", "publish_date",
        "retrieved_date", "evidence_quote", "comparison_eligible", "notes"]
with out.open("w", encoding="utf-8-sig", newline="") as f:
    w = csv.DictWriter(f, fieldnames=cols)
    w.writeheader()
    for province, metric, raw_value, raw_unit in OBS:
        name, std_unit, eligible, note = METRICS[metric]
        if (province, metric) in OVERRIDES:
            eligible, note = OVERRIDES[(province, metric)]
        src_id = source_for(province, metric)
        src = SOURCES.get(src_id, {"title": "UNKNOWN", "url": "", "tier": 3, "publisher": "", "date": ""})
        factor = UNIT_TO_STANDARD.get((raw_unit, std_unit), 1.0)
        std_value = round(float(raw_value) * factor, 4)
        quote = QUOTES.get(province, {}).get(metric, "")
        w.writerow({
            "region": province, "year": 2024, "metric_code": metric,
            "raw_value": raw_value, "raw_unit": raw_unit,
            "standard_value": std_value, "standard_unit": std_unit,
            "source_id": src_id, "source_title": src["title"], "source_url": src["url"],
            "source_tier": src["tier"], "publisher": src["publisher"], "publish_date": src["date"],
            "retrieved_date": "2026-12-17", "evidence_quote": quote,
            "comparison_eligible": str(eligible).lower(), "notes": note,
        })

# 省份清单
with (REF / "provinces.csv").open("w", encoding="utf-8-sig", newline="") as f:
    w = csv.writer(f); w.writerow(["adcode", "province", "admin_type"]); w.writerows(PROVINCES)

# 指标字典
with (REF / "metric_dictionary.csv").open("w", encoding="utf-8-sig", newline="") as f:
    w = csv.writer(f); w.writerow(["metric_code", "metric_name", "standard_unit", "comparison_eligible", "definition_note"])
    for code, (name, unit, eligible, note) in METRICS.items():
        w.writerow([code, name, unit, str(eligible).lower(), note])

# 来源目录
with (ROOT / "docs" / "source_catalog.csv").open("w", encoding="utf-8-sig", newline="") as f:
    w = csv.writer(f); w.writerow(["source_id", "title", "publisher", "url", "publish_date", "source_tier", "local_file"])
    for sid, s in SOURCES.items():
        w.writerow([sid, s["title"], s["publisher"], s["url"], s["date"], s["tier"],
                    "data/raw/downloads/gd.pdf" if sid == "guangdong_hr" else ""])

# 人口分母表（仅使用已核验的官方来源；16-59 仅山东从人口结构推算）
pop_rows = [
    ("北京", 2024, 2183.2, None, "beijing_stats", "年末全市常住人口2183.2万人"),
    ("上海", 2024, 2480.26, None, "shanghai_stats", "至年末，全市常住人口为2480.26万人"),
    ("浙江", 2024, 6670, None, "zhejiang_stats", "年末全省常住人口6670万人"),
    ("江苏", 2024, 8526, None, "jiangsu_pop", "数字看江苏：2024年全省人口8526万人"),
    ("山东", 2024, 10080.17, round(10080.17 * 57.39 / 100, 2), "shandong_stats", "年末常住人口10080.17万人；16-59岁占57.39%"),
    ("湖北", 2024, 5834, None, "hubei_stats", "年末全省常住人口5834万人"),
    ("福建", 2024, 4193, None, "fujian_stats", "年末常住人口4193万人"),
    ("湖南", 2024, 6539, round(6539 * 58.45 / 100, 2), "hunan_stats", "年末全省常住人口6539万人；16-59岁占58.45%"),
]
with (REF / "population_2024.csv").open("w", encoding="utf-8-sig", newline="") as f:
    w = csv.writer(f); w.writerow(["province", "year", "resident_population_wan", "population_16_59_wan", "source_id", "note"])
    w.writerows(pop_rows)

# 全国年度趋势（从2022/2024年国家统计局公报反推，明确标注推导）
national = [
    (2021, "new_urban_employment", 1269, "万人", "nbs_2022", "2022年公报载1206万人，比上年少增63万人，反推2021=1269"),
    (2022, "new_urban_employment", 1206, "万人", "nbs_2022", "原文：全年城镇新增就业1206万人，比上年少增63万人"),
    (2023, "new_urban_employment", 1244, "万人", "nbs_2024", "2024年公报载1256万人，比上年多增12万人，反推2023=1244"),
    (2024, "new_urban_employment", 1256, "万人", "nbs_2024", "原文：全年全国城镇新增就业1256万人，比上年多增12万人"),
]
with (RAW / "national_trend.csv").open("w", encoding="utf-8-sig", newline="") as f:
    w = csv.writer(f); w.writerow(["year", "metric_code", "value", "unit", "source_id", "derivation_note"])
    w.writerows(national)

# 保存来源说明，方便人工复核
with (ROOT / "docs" / "evidence_quotes.csv").open("w", encoding="utf-8-sig", newline="") as f:
    w = csv.writer(f); w.writerow(["province", "metric_code", "quote"])
    for p, metrics in QUOTES.items():
        for m, q in metrics.items():
            w.writerow([p, m, q])

print("wrote", out, "rows", len(OBS))
print("provinces", len(PROVINCES), "metrics", len(METRICS))
