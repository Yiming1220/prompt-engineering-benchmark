"""
模拟 LLM 引擎
不调用真实 API，用规则 + 模板生成高质量回复
代码结构和真实 API 调用完全一样 —— 以后换成真实 API 只需改这一个文件

如果有 API key，把 USE_REAL_API 改为 True，填入 key 即可切换
"""

import random
import time
from knowledge_base import MODELS_DB, get_available_models, format_model_card, BUSINESS_RULES

# =============================================================================
# 配置：切换真实 API / 模拟
# =============================================================================
USE_REAL_API = False  # 改为 True 并填入 key 即可使用真实 API
API_KEY = ""  # 填入你的 OpenAI API key

# =============================================================================
# 模拟 LLM 引擎
# =============================================================================

class SimulatedLLM:
    """
    模拟 LLM 的回复生成
    根据 system prompt 风格和用户问题，基于知识库生成合理回复
    模拟不同 prompt 策略的效果差异
    """
    
    def __init__(self):
        self.call_count = 0
    
    def chat(self, messages, temperature=0.7):
        """
        模拟 API 调用
        输入格式和 OpenAI API 完全一致：
        messages = [{"role": "system", "content": "..."}, {"role": "user", "content": "..."}]
        
        返回格式也一致：
        {"content": "...", "usage": {"prompt_tokens": N, "completion_tokens": N}}
        """
        self.call_count += 1
        
        # 解析 messages
        system_msg = ""
        user_msg = ""
        has_few_shot = False
        is_cot = False
        
        for msg in messages:
            if msg["role"] == "system":
                system_msg = msg["content"]
            elif msg["role"] == "user":
                user_msg = msg["content"]
            elif msg["role"] == "assistant":
                has_few_shot = True
        
        if "请按以下步骤思考" in user_msg:
            is_cot = True
            # 提取真实问题（去掉 CoT 引导）
            user_msg = user_msg.split("\n\n请按以下步骤思考")[0]
        
        # 判断 system prompt 风格
        style = "professional"
        if "亲切热情" in system_msg or "亲和" in system_msg:
            style = "friendly"
        elif "促成合作" in system_msg or "销售" in system_msg:
            style = "sales"
        
        # 生成回复
        response = self._generate_response(user_msg, style, has_few_shot, is_cot)
        
        # 模拟 token 计数
        prompt_tokens = sum(len(m["content"]) // 2 for m in messages)
        completion_tokens = len(response) // 2
        
        # 模拟延迟
        time.sleep(0.3)
        
        return {
            "content": response,
            "usage": {
                "prompt_tokens": prompt_tokens,
                "completion_tokens": completion_tokens,
                "total_tokens": prompt_tokens + completion_tokens,
            }
        }
    
    def _generate_response(self, question, style, has_few_shot, is_cot):
        """根据问题类型和风格生成回复"""
        q = question.lower()
        
        # 识别问题类型
        if any(w in q for w in ["推荐", "找", "有没有", "哪个", "哪位", "模特"]):
            return self._recommend_models(question, style, has_few_shot, is_cot)
        elif any(w in q for w in ["价格", "多少钱", "报价", "费用", "预算", "单价"]):
            return self._pricing_response(question, style, has_few_shot, is_cot)
        elif any(w in q for w in ["档期", "时间", "有空", "可以拍"]):
            return self._schedule_response(question, style, has_few_shot, is_cot)
        elif any(w in q for w in ["合同", "签约", "定金", "流程", "抬头"]):
            return self._contract_response(question, style, has_few_shot, is_cot)
        elif any(w in q for w in ["拍摄", "准备", "当天", "妆发", "rundown"]):
            return self._shoot_response(question, style, has_few_shot, is_cot)
        elif any(w in q for w in ["发票", "开票", "尾款", "结算", "付款"]):
            return self._payment_response(question, style, has_few_shot, is_cot)
        elif any(w in q for w in ["差旅", "机票", "酒店", "交通"]):
            return self._travel_response(question, style, has_few_shot, is_cot)
        elif any(w in q for w in ["超时", "加时", "延时"]):
            return self._overtime_response(question, style, has_few_shot, is_cot)
        else:
            return self._general_response(question, style, has_few_shot, is_cot)
    
    def _style_prefix(self, style):
        if style == "friendly":
            return random.choice(["亲，", "您好呀～", "嗨～", ""])
        elif style == "sales":
            return random.choice(["好消息！", "非常好的选择！", ""])
        return ""
    
    def _style_suffix(self, style):
        if style == "friendly":
            return random.choice(["\n\n还有什么想了解的，随时问我哦～", "\n\n期待合作呢！", "\n\n有任何问题随时沟通～"])
        elif style == "sales":
            return random.choice(["\n\n建议尽早确认，热门模特档期很紧张！", "\n\n现在确认可以优先锁定最佳档期！", "\n\n需要我现在就帮您预留档期吗？"])
        return random.choice(["\n\n如需进一步沟通，请随时联系。", "\n\n请问还有其他需要了解的吗？", ""])
    
    def _cot_prefix(self, analysis):
        return f"""让我分析一下您的需求：

{analysis}

基于以上分析，我的建议如下：

"""
    
    def _recommend_models(self, q, style, few_shot, cot):
        # 简单关键词匹配推荐
        gender = "女" if any(w in q for w in ["女", "女模", "女生"]) else None
        if any(w in q for w in ["男", "男模", "男生"]):
            gender = "男"
        
        models = MODELS_DB
        if gender:
            models = [m for m in models if m["gender"] == gender]
        
        # 预算筛选
        budget = None
        for w in ["3000", "5000", "8000", "10000", "15000"]:
            if w in q:
                budget = int(w)
                models = [m for m in models if m["day_rate"] <= budget]
        
        if not models:
            models = MODELS_DB[:3]
        
        selected = models[:3]
        
        prefix = self._style_prefix(style)
        suffix = self._style_suffix(style)
        
        cards = "\n\n".join([f"{i+1}. {format_model_card(m)}" for i, m in enumerate(selected)])
        
        response = f"{prefix}根据您的需求，为您推荐以下模特：\n\n{cards}"
        
        if few_shot:
            response += "\n\n需要查看她们的模卡或了解具体报价吗？我可以根据您的拍摄需求出一份详细方案。"
        
        if cot:
            analysis = "1. 客户需求：寻找合适的模特资源\n2. 匹配条件：根据风格、预算、档期筛选\n3. 推荐策略：优先推荐匹配度最高的模特"
            response = self._cot_prefix(analysis) + response
        
        return response + suffix
    
    def _pricing_response(self, q, style, few_shot, cot):
        prefix = self._style_prefix(style)
        suffix = self._style_suffix(style)
        
        # 检查是否问特定模特
        model = None
        for m in MODELS_DB:
            if m["name"] in q:
                model = m
                break
        
        if model:
            base = f"""{prefix}关于{model['name']}的报价：

基础价格：
- 全天（8小时）：¥{model['day_rate']:,}
- 半天（4小时）：¥{model['half_day_rate']:,}
- 超时费：¥{model['overtime_per_hour']:,}/小时

最终价格需要根据以下因素调整：
1. 拍摄形式：平面拍摄 / 视频拍摄 / 直播 / 走秀
2. 发放范围：仅线上（基础价）/ 线上+线下（×1.5）/ 全渠道（×2.0）/ 全球（×3.0）
3. 使用期限：1年（基础价）/ 2年（×1.5）/ 永久买断（×3.0）

请告诉我您的拍摄形式和图片使用范围，我来给您算一个准确的报价。"""
        else:
            base = f"""{prefix}我们的价格体系如下：

【模特日费范围】
- 电商/商业拍摄：¥3,000 - ¥8,000/天
- 高端时装/杂志：¥8,000 - ¥15,000/天
- 具体价格取决于模特资历和合作品牌

【价格调整因素】
1. 发放范围：
   - 仅线上：基础价
   - 线上+线下：基础价 × 1.5
   - 全渠道（含户外大屏）：基础价 × 2.0
   - 全球范围：基础价 × 3.0

2. 使用期限：
   - 1年：基础价
   - 2年：基础价 × 1.5
   - 永久买断：基础价 × 3.0

3. 超时费：超过8小时后按小时收费，费率因模特而异

请问您的预算范围和拍摄需求是？我可以推荐最合适的方案。"""
        
        if cot:
            analysis = "1. 客户关心价格信息\n2. 需要区分基础价和调整因素\n3. 应主动询问需求以便精准报价"
            base = self._cot_prefix(analysis) + base
        
        return base + suffix
    
    def _schedule_response(self, q, style, few_shot, cot):
        prefix = self._style_prefix(style)
        suffix = self._style_suffix(style)
        
        model = None
        for m in MODELS_DB:
            if m["name"] in q:
                model = m
                break
        
        if model:
            dates = ", ".join(model["available_dates"][:8])
            base = f"""{prefix}{model['name']}近期可用档期：
{dates}

{'注意：' + model['name'] + '坐标' + model['location'] + '，如在外地拍摄需要提前安排差旅（机票+酒店费用由客户承担）。' if model['travel_required'] else model['name'] + '坐标' + model['location'] + '，本地拍摄无需额外差旅费用。'}

建议尽早确认档期，确认后需支付30%定金锁定。"""
        else:
            base = f"""{prefix}请问您想了解哪位模特的档期呢？我们目前旗下模特的近期可用情况：

"""
            for m in MODELS_DB:
                dates_str = ", ".join(m["available_dates"][:3]) + "..."
                base += f"- {m['name']}：{dates_str}\n"
            
            base += "\n请告诉我您的拍摄日期，我来查看哪些模特有空。"
        
        if cot:
            analysis = "1. 客户询问档期信息\n2. 需要提供具体可用日期\n3. 应提醒档期确认流程和定金要求"
            base = self._cot_prefix(analysis) + base
        
        return base + suffix
    
    def _contract_response(self, q, style, few_shot, cot):
        prefix = self._style_prefix(style)
        suffix = self._style_suffix(style)
        rules = BUSINESS_RULES
        
        base = f"""{prefix}我们的合同流程如下：

{chr(10).join(rules['contract_flow'])}

合同中需要您提供：
- 公司全称（用于合同抬头和开票）
- 拍摄日期和时长
- 拍摄内容描述
- 图片/视频使用范围和期限

定金支付方式：银行转账（公对公）
定金到账后档期正式锁定，我方会发送拍摄确认函。

请问贵公司的全称是？我可以开始准备合同。"""
        
        if cot:
            analysis = "1. 客户了解合同流程\n2. 需要完整说明每个步骤\n3. 应主动收集合同所需信息（公司抬头等）"
            base = self._cot_prefix(analysis) + base
        
        return base + suffix
    
    def _shoot_response(self, q, style, few_shot, cot):
        prefix = self._style_prefix(style)
        suffix = self._style_suffix(style)
        rules = BUSINESS_RULES
        
        base = f"""{prefix}关于拍摄安排：

【拍摄前准备】
{chr(10).join(rules['pre_shoot'])}

【拍摄当天流程】
{chr(10).join(rules['shoot_day'])}

重要提醒：
- 费用从妆发开始计时，请合理安排时间
- 8小时为一个全天，超时按小时收费
- 建议提前准备好 Moodboard 和 Rundown，提高拍摄效率"""
        
        if cot:
            analysis = "1. 客户关心拍摄流程\n2. 需要区分拍摄前、当天的工作\n3. 应强调计时规则和准备事项"
            base = self._cot_prefix(analysis) + base
        
        return base + suffix
    
    def _payment_response(self, q, style, few_shot, cot):
        prefix = self._style_prefix(style)
        suffix = self._style_suffix(style)
        rules = BUSINESS_RULES
        
        base = f"""{prefix}关于结算和发票：

【拍摄后结算流程】
{chr(10).join(rules['post_shoot'])}

【发票信息】
- 发票类型：{', '.join(rules['invoice']['类型'])}
- 税率：{rules['invoice']['税率']}
- 开票周期：{rules['invoice']['开票周期']}

付款方式：银行转账（公对公）
尾款支付：按合同约定，通常在拍摄完成后15-30个工作日内

请问您需要增值税普通发票还是专用发票？"""
        
        if cot:
            analysis = "1. 客户关心付款和发票\n2. 需要说明结算流程和发票类型\n3. 应主动询问发票需求"
            base = self._cot_prefix(analysis) + base
        
        return base + suffix
    
    def _travel_response(self, q, style, few_shot, cot):
        prefix = self._style_prefix(style)
        suffix = self._style_suffix(style)
        
        base = f"""{prefix}关于差旅安排：

如果模特坐标与拍摄地不在同一城市，差旅费用由客户承担，包括：
- 往返机票（经济舱）或高铁票
- 住宿（标准商务酒店）
- 当地交通

安排流程：
1. 拍摄前至少2天确认差旅需求
2. 我方可协助预订，也可由客户方直接安排
3. 差旅费用实报实销，不含在模特日费中

目前我们旗下模特的坐标分布：
- 上海：李思雨、王艺霏
- 北京：张子涵
- 深圳：陈逸飞
- 杭州：苏晓曼

请问您的拍摄地点在哪里？我来确认是否需要安排差旅。"""
        
        if cot:
            analysis = "1. 客户询问差旅相关\n2. 需要说明费用承担方和安排流程\n3. 应提供模特坐标信息便于判断"
            base = self._cot_prefix(analysis) + base
        
        return base + suffix
    
    def _overtime_response(self, q, style, few_shot, cot):
        prefix = self._style_prefix(style)
        suffix = self._style_suffix(style)
        
        base = f"""{prefix}关于超时费用：

计时规则：
- 从模特开始妆发时计时（不是从正式拍摄开始）
- 半天 = 4小时以内
- 全天 = 8小时以内
- 超过8小时后，按小时收取超时费

各模特超时费率：
"""
        for m in MODELS_DB:
            base += f"- {m['name']}：¥{m['overtime_per_hour']:,}/小时\n"
        
        base += "\n超时需提前与经纪人沟通确认，拍摄结束后在工作确认单上注明实际工时。"
        
        if cot:
            analysis = "1. 客户关心超时收费\n2. 需要说明计时起点和费率\n3. 应列出各模特的具体费率"
            base = self._cot_prefix(analysis) + base
        
        return base + suffix
    
    def _general_response(self, q, style, few_shot, cot):
        prefix = self._style_prefix(style)
        suffix = self._style_suffix(style)
        
        base = f"""{prefix}感谢您的咨询！我是模特经纪公司的客服，可以为您提供以下服务：

1. 模特推荐：根据您的拍摄需求推荐合适的模特
2. 档期查询：查看模特的可用时间
3. 价格咨询：根据拍摄形式、发放范围报价
4. 合同流程：说明签约和定金流程
5. 拍摄安排：协调拍摄前后的各项事宜
6. 发票结算：处理付款和开票

请问您有什么具体需求呢？"""
        
        if cot:
            analysis = "1. 客户的问题较为笼统\n2. 需要引导客户明确需求\n3. 应展示我们能提供的服务范围"
            base = self._cot_prefix(analysis) + base
        
        return base + suffix


# =============================================================================
# 统一接口
# =============================================================================

def get_llm():
    """获取 LLM 实例（模拟或真实）"""
    if USE_REAL_API and API_KEY:
        # 未来切换真实 API 时在这里实现
        # from openai import OpenAI
        # client = OpenAI(api_key=API_KEY)
        # ...
        pass
    return SimulatedLLM()


if __name__ == "__main__":
    llm = get_llm()
    
    # 测试
    messages = [
        {"role": "system", "content": "你是模特经纪公司客服"},
        {"role": "user", "content": "我想找一个女模特拍电商图"}
    ]
    
    result = llm.chat(messages)
    print("=== 测试回复 ===")
    print(result["content"][:200] + "...")
    print(f"\nTokens: {result['usage']}")
