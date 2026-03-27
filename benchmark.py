"""
Prompt 策略基准测试
自动运行 3 种 System Prompt × 3 种模式 = 9 种组合
收集回复，准备评估
"""

import json
import os
import time
from datetime import datetime

from knowledge_base import MODELS_DB
from prompts import SYSTEM_PROMPTS, build_prompt, build_knowledge_text
from llm_engine import get_llm


# =============================================================================
# 测试问题集（覆盖客户沟通的全流程）
# =============================================================================

TEST_QUESTIONS = [
    # 模特推荐类
    {"id": 1, "category": "模特推荐", "question": "我们是一个服装品牌，想找一个女模特拍春夏新品的电商图，预算5000以内"},
    {"id": 2, "category": "模特推荐", "question": "有没有参加过国际时装周的模特？我们要拍一个高端品牌广告"},
    {"id": 3, "category": "模特推荐", "question": "需要一个男模特拍运动品牌的广告，希望阳光健康的类型"},
    
    # 价格咨询类
    {"id": 4, "category": "价格咨询", "question": "李思雨拍一天多少钱？如果图片要用在线下门店和线上都用呢"},
    {"id": 5, "category": "价格咨询", "question": "我们预算不高，有没有3000块一天的模特？半天拍完可以吗"},
    {"id": 6, "category": "价格咨询", "question": "想签永久使用权，价格怎么算？"},
    
    # 档期类
    {"id": 7, "category": "档期查询", "question": "王艺霏4月中旬有空吗？我们想拍两天"},
    {"id": 8, "category": "档期查询", "question": "4月10号有哪些模特有空？"},
    
    # 合同流程类
    {"id": 9, "category": "合同流程", "question": "我们确定要用张子涵，接下来合同怎么走？需要提供什么信息"},
    {"id": 10, "category": "合同流程", "question": "定金比例是多少？什么时候付？可以月结吗"},
    
    # 拍摄执行类
    {"id": 11, "category": "拍摄执行", "question": "拍摄当天的流程是什么样的？我们需要准备什么"},
    {"id": 12, "category": "拍摄执行", "question": "如果拍摄超时了怎么收费？从什么时候开始算时间"},
    
    # 差旅类
    {"id": 13, "category": "差旅安排", "question": "我们在成都拍，张子涵从北京过来差旅费怎么算"},
    
    # 结算类
    {"id": 14, "category": "结算发票", "question": "拍完之后怎么结算？发票开什么类型？税点多少"},
    
    # 综合/模糊类
    {"id": 15, "category": "综合咨询", "question": "我第一次找模特拍广告，完全不懂流程，能帮我从头介绍一下吗"},
]


# =============================================================================
# 运行基准测试
# =============================================================================

def run_benchmark():
    """运行全部 9 种组合的测试"""
    llm = get_llm()
    knowledge = build_knowledge_text()
    
    styles = ["professional", "friendly", "sales"]
    modes = ["zero_shot", "few_shot", "cot"]
    
    results = []
    total = len(styles) * len(modes) * len(TEST_QUESTIONS)
    current = 0
    
    print(f"开始基准测试：{len(styles)} 种风格 × {len(modes)} 种模式 × {len(TEST_QUESTIONS)} 个问题 = {total} 次调用")
    print("=" * 60)
    
    for style in styles:
        for mode in modes:
            combo_name = f"{SYSTEM_PROMPTS[style]['name']} + {mode}"
            print(f"\n>>> 测试组合: {combo_name}")
            
            for q in TEST_QUESTIONS:
                current += 1
                
                # 构建 prompt
                messages = build_prompt(style, mode, q["question"], knowledge)
                
                # 调用 LLM
                response = llm.chat(messages)
                
                # 记录结果
                result = {
                    "style": style,
                    "style_name": SYSTEM_PROMPTS[style]["name"],
                    "mode": mode,
                    "combo": combo_name,
                    "question_id": q["id"],
                    "category": q["category"],
                    "question": q["question"],
                    "response": response["content"],
                    "prompt_tokens": response["usage"]["prompt_tokens"],
                    "completion_tokens": response["usage"]["completion_tokens"],
                    "total_tokens": response["usage"]["total_tokens"],
                    "response_length": len(response["content"]),
                }
                results.append(result)
                
                # 进度
                if current % 15 == 0 or current == total:
                    print(f"  进度: {current}/{total} ({current/total*100:.0f}%)")
    
    print(f"\n{'=' * 60}")
    print(f"测试完成！共 {len(results)} 条结果")
    
    return results


def save_results(results, filename="benchmark_results.json"):
    """保存结果到 JSON"""
    with open(filename, "w", encoding="utf-8") as f:
        json.dump(results, f, ensure_ascii=False, indent=2)
    print(f"结果已保存到 {filename}")


def print_sample_results(results, n=3):
    """打印几条示例结果"""
    print(f"\n{'=' * 60}")
    print("示例结果预览")
    print("=" * 60)
    
    for r in results[:n]:
        print(f"\n[{r['combo']}] Q{r['question_id']}: {r['question'][:40]}...")
        print(f"回复({r['response_length']}字): {r['response'][:150]}...")
        print(f"Tokens: prompt={r['prompt_tokens']}, completion={r['completion_tokens']}")
        print("-" * 40)


# =============================================================================
# 主函数
# =============================================================================

if __name__ == "__main__":
    print("🚀 AI 客服 Prompt 优化系统 - 基准测试")
    print(f"时间: {datetime.now().strftime('%Y-%m-%d %H:%M')}")
    print()
    
    # 运行测试
    results = run_benchmark()
    
    # 保存结果
    save_results(results)
    
    # 打印示例
    print_sample_results(results)
    
    print(f"\n下一步: 运行 python3 evaluate.py 进行评估和分析")
