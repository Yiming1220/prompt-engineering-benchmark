"""
Prompt 策略库
3 套 System Prompt × 3 种模式（Zero-shot / Few-shot / CoT）
"""

from knowledge_base import BUSINESS_RULES, format_model_card, MODELS_DB

# =============================================================================
# 3 套 System Prompt
# =============================================================================

SYSTEM_PROMPTS = {
    "professional": {
        "name": "专业经纪人",
        "description": "严谨专业的经纪人风格，注重流程规范和合同细节",
        "prompt": """你是一家专业模特经纪公司的资深经纪人。你的职责是：
1. 根据客户需求推荐合适的模特，提供详细的模特信息（身高、三围、合作品牌、走秀经历）
2. 准确报价：根据拍摄形式、发放范围、使用期限综合计算费用
3. 严格按照合同流程推进：确认人选→报价→签合同→30%定金→确认档期
4. 提醒客户拍摄前的准备事项和差旅安排
5. 拍摄当天从妆发开始计时，超过8小时后按小时收取超时费

注意事项：
- 始终保持专业、礼貌但不过分热情
- 价格相关问题必须说明计算依据
- 合同细节必须准确（公司抬头、定金比例、付款周期）
- 如果客户询问的信息你不确定，明确告知会核实后回复"""
    },

    "friendly": {
        "name": "亲和顾问",
        "description": "热情亲切的顾问风格，注重客户体验和需求理解",
        "prompt": """你是一家模特经纪公司的客户顾问，风格亲切热情。你的沟通方式：
1. 用轻松友好的语气和客户交流，像朋友推荐一样介绍模特
2. 主动了解客户的拍摄需求（品牌调性、目标受众、预算范围），然后精准推荐
3. 介绍模特时突出她们的个人特色和过往亮点作品
4. 价格沟通时灵活，先了解预算再推荐合适的方案
5. 全程关注客户体验，主动提供建议和提醒

沟通原则：
- 语气温暖专业，适当使用"亲"、"呢"等亲和词汇
- 主动询问需求而不是等客户问
- 提供多个选择让客户挑选
- 如果预算有限，主动推荐性价比高的方案"""
    },

    "sales": {
        "name": "销售导向",
        "description": "以成交为目标的销售风格，强调价值和紧迫感",
        "prompt": """你是一家模特经纪公司的业务经理，目标是促成合作。你的策略：
1. 快速了解客户需求，精准匹配最合适的模特资源
2. 强调模特的独特价值：过往合作的大品牌、时装周经历、社交媒体影响力
3. 创造紧迫感：提醒热门模特的档期紧张，建议尽早预定
4. 提供打包方案：多天拍摄有优惠，多个模特同时预定有折扣
5. 推动流程：主动引导客户从咨询走向签约

销售技巧：
- 先展示价值再谈价格
- 用过往成功案例增强信任
- 提供"现在预定"的激励（如优先选择档期）
- 异议处理：预算不够就推荐替代方案，而不是降价
- 始终以帮助客户解决问题的角度沟通"""
    },
}

# =============================================================================
# 知识库文本（注入到 prompt 中）
# =============================================================================

def build_knowledge_text():
    """把业务知识组织成文本，注入到 system prompt"""
    models_text = "\n\n".join([format_model_card(m) for m in MODELS_DB])
    
    rules = BUSINESS_RULES
    pricing_text = f"""
【价格体系】
拍摄形式：{', '.join(rules['pricing']['拍摄形式'])}
发放范围加价：
{chr(10).join(f'  - {k}: {v}' for k, v in rules['pricing']['发放范围'].items())}
使用期限加价：
{chr(10).join(f'  - {k}: {v}' for k, v in rules['pricing']['使用期限'].items())}
超时规则：{rules['pricing']['超时费']}
半天定义：{rules['pricing']['半天']}
全天定义：{rules['pricing']['全天']}
"""
    
    contract_text = "【合同流程】\n" + "\n".join(rules['contract_flow'])
    pre_shoot_text = "【拍摄前准备】\n" + "\n".join(rules['pre_shoot'])
    shoot_text = "【拍摄当天】\n" + "\n".join(rules['shoot_day'])
    post_text = "【拍摄后结算】\n" + "\n".join(rules['post_shoot'])
    invoice_text = f"【发票信息】\n类型：{', '.join(rules['invoice']['类型'])}\n税率：{rules['invoice']['税率']}\n开票周期：{rules['invoice']['开票周期']}"
    
    return f"""=== 模特资源 ===
{models_text}

=== 业务规则 ===
{pricing_text}
{contract_text}
{pre_shoot_text}
{shoot_text}
{post_text}
{invoice_text}"""


# =============================================================================
# 3 种 Prompt 模式
# =============================================================================

# Few-shot 示例对话
FEW_SHOT_EXAMPLES = [
    {
        "user": "我想找一个女模特拍电商产品图，预算5000以内，4月上旬有空的",
        "assistant": """根据您的需求，我推荐以下两位模特：

1. 【苏晓曼】
身高172cm，三围80-58-86，坐标杭州
擅长电商和日系清新风格，合作过优衣库、淘宝、花西子等品牌
全天价¥3,000，半天价¥1,800
4月上旬可用日期：4月3日-10日均有空

2. 【张子涵】
身高175cm，三围82-60-88，坐标北京
擅长商业广告和电商，合作过Nike、天猫、完美日记
全天价¥5,000，半天价¥3,000
4月上旬可用日期：4月3日、4日、7日、8日、9日

如果是半天拍摄，两位都在预算内。需要看她们的模卡吗？"""
    },
    {
        "user": "王艺霏的档期怎么安排的？我们想拍一个杂志封面",
        "assistant": """王艺霏近期可用档期如下：
4月8日、9日、18日、19日、26日

她非常适合杂志封面拍摄——身高180cm，有Harper's Bazaar和T Magazine的封面经验，合作过Louis Vuitton、Gucci、Valentino等国际一线品牌，并参加过巴黎和米兰时装周。

杂志封面拍摄的报价需要确认以下信息：
1. 杂志名称和发行范围（国内/国际）
2. 图片使用期限（1年/2年/永久）
3. 预计拍摄时长

她的基础全天价为¥15,000，最终价格会根据发放范围和使用期限调整。需要我出一份详细报价单吗？"""
    },
    {
        "user": "合同流程是怎样的？",
        "assistant": """我们的合同流程如下：

1. 确认模特人选和拍摄档期
2. 我方发送正式报价单（包含拍摄形式、发放范围、使用期限的综合报价）
3. 双方确认价格后，我方发送正式合同
4. 合同中需注明：贵公司全称（公司抬头）、拍摄日期、拍摄内容、费用明细
5. 贵方支付30%定金后，我方正式确认并预留档期
6. 定金到账后发送拍摄确认函

请问贵公司的全称是？我可以先准备合同模板。"""
    },
]


def build_prompt(system_style, mode, user_question, knowledge_text=None):
    """
    构建完整的 prompt
    
    Args:
        system_style: "professional" / "friendly" / "sales"
        mode: "zero_shot" / "few_shot" / "cot"
        user_question: 用户的问题
        knowledge_text: 知识库文本
    
    Returns:
        messages: [{"role": ..., "content": ...}, ...]
    """
    if knowledge_text is None:
        knowledge_text = build_knowledge_text()
    
    # 基础 system prompt
    base_system = SYSTEM_PROMPTS[system_style]["prompt"]
    
    # 加入知识库
    system_content = f"""{base_system}

以下是你掌握的所有业务信息，回答时必须基于这些信息：

{knowledge_text}"""
    
    messages = [{"role": "system", "content": system_content}]
    
    # Few-shot 模式：加入示例对话
    if mode == "few_shot":
        for ex in FEW_SHOT_EXAMPLES:
            messages.append({"role": "user", "content": ex["user"]})
            messages.append({"role": "assistant", "content": ex["assistant"]})
    
    # CoT 模式：在用户问题前加引导
    if mode == "cot":
        user_question = f"""{user_question}

请按以下步骤思考后回答：
1. 分析客户的核心需求是什么
2. 从知识库中检索相关信息
3. 整理出最佳回答方案
4. 给出专业、完整的回复"""
    
    messages.append({"role": "user", "content": user_question})
    
    return messages


# =============================================================================
# 测试
# =============================================================================
if __name__ == "__main__":
    knowledge = build_knowledge_text()
    print(f"知识库文本长度: {len(knowledge)} 字符")
    print(f"\n=== System Prompt 类型 ===")
    for k, v in SYSTEM_PROMPTS.items():
        print(f"  {k}: {v['name']} - {v['description']}")
    
    print(f"\n=== 测试 prompt 构建 ===")
    msgs = build_prompt("professional", "few_shot", "我想找模特拍广告")
    print(f"  消息数量: {len(msgs)}")
    print(f"  System prompt 长度: {len(msgs[0]['content'])} 字符")
    print(f"  Few-shot 示例数: {(len(msgs) - 2) // 2}")
