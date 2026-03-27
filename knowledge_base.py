"""
模特经纪公司知识库
包含模特信息、价格体系、合同流程、拍摄流程等
"""

# =============================================================================
# 模特数据库
# =============================================================================
MODELS_DB = [
    {
        "name": "李思雨",
        "gender": "女",
        "height": 178,
        "measurements": "84-62-89",
        "age": 24,
        "location": "上海",
        "style": ["高端时装", "美妆", "珠宝"],
        "brands": ["Dior", "Chanel", "Vogue China", "ELLE", "Marie Claire"],
        "runway": ["上海时装周 2024", "深圳时装周 2023"],
        "day_rate": 8000,
        "half_day_rate": 5000,
        "overtime_per_hour": 1500,
        "available_dates": ["2026-04-05", "2026-04-06", "2026-04-10", "2026-04-11", "2026-04-12",
                           "2026-04-15", "2026-04-20", "2026-04-21", "2026-04-25"],
        "travel_required": False,
        "comp_card_file": "lisuyu_compcard.pdf",
    },
    {
        "name": "张子涵",
        "gender": "女",
        "height": 175,
        "measurements": "82-60-88",
        "age": 22,
        "location": "北京",
        "style": ["商业广告", "电商", "生活方式"],
        "brands": ["Nike", "Adidas", "天猫", "小红书", "完美日记"],
        "runway": ["北京时装周 2024"],
        "day_rate": 5000,
        "half_day_rate": 3000,
        "overtime_per_hour": 800,
        "available_dates": ["2026-04-03", "2026-04-04", "2026-04-07", "2026-04-08", "2026-04-09",
                           "2026-04-14", "2026-04-16", "2026-04-17", "2026-04-22", "2026-04-23"],
        "travel_required": True,
        "comp_card_file": "zhangzihan_compcard.pdf",
    },
    {
        "name": "王艺霏",
        "gender": "女",
        "height": 180,
        "measurements": "86-63-90",
        "age": 26,
        "location": "上海",
        "style": ["高定", "封面", "艺术片"],
        "brands": ["Louis Vuitton", "Gucci", "Harper's Bazaar", "T Magazine", "Valentino"],
        "runway": ["巴黎时装周 2024", "米兰时装周 2023", "上海时装周 2024"],
        "day_rate": 15000,
        "half_day_rate": 9000,
        "overtime_per_hour": 2500,
        "available_dates": ["2026-04-08", "2026-04-09", "2026-04-18", "2026-04-19", "2026-04-26"],
        "travel_required": False,
        "comp_card_file": "wangyifei_compcard.pdf",
    },
    {
        "name": "陈逸飞",
        "gender": "男",
        "height": 186,
        "measurements": "98-78-95",
        "age": 25,
        "location": "深圳",
        "style": ["男装", "运动", "商务"],
        "brands": ["Zara", "H&M", "GQ", "Men's Health", "安踏"],
        "runway": ["深圳时装周 2024", "广州时装周 2023"],
        "day_rate": 6000,
        "half_day_rate": 3500,
        "overtime_per_hour": 1000,
        "available_dates": ["2026-04-03", "2026-04-05", "2026-04-06", "2026-04-10", "2026-04-11",
                           "2026-04-13", "2026-04-15", "2026-04-20", "2026-04-24", "2026-04-25"],
        "travel_required": True,
        "comp_card_file": "chenyifei_compcard.pdf",
    },
    {
        "name": "苏晓曼",
        "gender": "女",
        "height": 172,
        "measurements": "80-58-86",
        "age": 21,
        "location": "杭州",
        "style": ["电商", "直播", "日系清新"],
        "brands": ["优衣库", "淘宝", "抖音", "得物", "花西子"],
        "runway": [],
        "day_rate": 3000,
        "half_day_rate": 1800,
        "overtime_per_hour": 500,
        "available_dates": ["2026-04-03", "2026-04-04", "2026-04-05", "2026-04-06", "2026-04-07",
                           "2026-04-08", "2026-04-09", "2026-04-10", "2026-04-11", "2026-04-14",
                           "2026-04-15", "2026-04-16", "2026-04-17", "2026-04-21", "2026-04-22"],
        "travel_required": True,
        "comp_card_file": "suxiaoman_compcard.pdf",
    },
]

# =============================================================================
# 业务规则
# =============================================================================
BUSINESS_RULES = {
    "pricing": {
        "拍摄形式": ["平面拍摄", "视频拍摄", "直播", "走秀", "活动出席"],
        "发放范围": {
            "仅线上": "基础价",
            "线上+线下": "基础价 × 1.5",
            "全渠道（含户外大屏/地铁广告）": "基础价 × 2.0",
            "全球范围": "基础价 × 3.0",
        },
        "使用期限": {
            "1年": "基础价",
            "2年": "基础价 × 1.5",
            "永久买断": "基础价 × 3.0",
        },
        "超时费": "按模特个人超时费率，从妆发开始计时，超过 8 小时后按小时收费",
        "半天": "4 小时以内按半天价",
        "全天": "8 小时以内按全天价",
    },
    "contract_flow": [
        "1. 客户确认模特人选和档期",
        "2. 经纪公司发送报价单（含拍摄形式、发放范围、使用期限的综合报价）",
        "3. 双方确认价格，经纪公司发送正式合同",
        "4. 合同需注明：客户公司全称（公司抬头）、拍摄日期、拍摄内容、费用明细",
        "5. 客户支付 30% 定金，经纪公司确认预留档期",
        "6. 定金到账后档期正式锁定，发送拍摄确认函",
    ],
    "pre_shoot": [
        "拍摄前 3 天：确认拍摄地址、时间、Rundown",
        "拍摄前 2 天：如需差旅，提前预订机票和酒店（费用由客户承担）",
        "拍摄前 1 天：通知模特，确认妆发要求、服装数量、拍摄风格",
        "客户需准备：拍摄场地、服装（如需）、参考图/Moodboard",
    ],
    "shoot_day": [
        "模特到场，从妆发开始计时",
        "全程经纪人/助理陪同",
        "按 Rundown 推进拍摄",
        "如超时需提前沟通，超时费从第 9 小时开始计算",
        "拍摄结束，双方签署工作确认单",
    ],
    "post_shoot": [
        "拍摄结束后 3 个工作日内确认最终费用",
        "经纪公司开具发票（增值税普通发票或专用发票）",
        "客户按合同约定时间支付尾款（通常拍摄后 15-30 个工作日）",
        "图片/视频使用需在合同约定的范围和期限内",
    ],
    "invoice": {
        "类型": ["增值税普通发票", "增值税专用发票"],
        "税率": "6%（文化服务）",
        "开票周期": "付款后 5 个工作日内",
    },
}

# =============================================================================
# 辅助函数
# =============================================================================
def get_model_info(name):
    """根据名字查找模特信息"""
    for m in MODELS_DB:
        if m["name"] == name:
            return m
    return None

def get_available_models(date=None, style=None, gender=None, max_budget=None):
    """根据条件筛选可用模特"""
    results = []
    for m in MODELS_DB:
        if date and date not in m["available_dates"]:
            continue
        if style and not any(s in m["style"] for s in (style if isinstance(style, list) else [style])):
            continue
        if gender and m["gender"] != gender:
            continue
        if max_budget and m["day_rate"] > max_budget:
            continue
        results.append(m)
    return results

def format_model_card(m):
    """格式化模特信息为可读文本"""
    lines = [
        f"【{m['name']}】",
        f"性别：{m['gender']} | 身高：{m['height']}cm | 三围：{m['measurements']}",
        f"年龄：{m['age']}岁 | 坐标：{m['location']}",
        f"风格：{', '.join(m['style'])}",
        f"合作品牌：{', '.join(m['brands'])}",
        f"走秀经历：{', '.join(m['runway']) if m['runway'] else '暂无'}",
        f"全天价：¥{m['day_rate']:,} | 半天价：¥{m['half_day_rate']:,} | 超时费：¥{m['overtime_per_hour']:,}/小时",
        f"近期可用档期：{', '.join(m['available_dates'][:5])}{'...' if len(m['available_dates']) > 5 else ''}",
        f"是否需要差旅：{'是（费用客户承担）' if m['travel_required'] else '否（本地）'}",
    ]
    return "\n".join(lines)


if __name__ == "__main__":
    # 测试
    print("=== 所有模特 ===")
    for m in MODELS_DB:
        print(f"{m['name']} | {m['height']}cm | ¥{m['day_rate']}/天 | {m['location']}")
    
    print("\n=== 查询：4月10日有空的女模特 ===")
    results = get_available_models(date="2026-04-10", gender="女")
    for m in results:
        print(f"  {m['name']} - {', '.join(m['style'])}")
    
    print("\n=== 模特详情 ===")
    print(format_model_card(MODELS_DB[0]))
