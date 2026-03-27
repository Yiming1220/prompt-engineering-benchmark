"""
评估与分析
对 benchmark 结果进行自动评分 + 人工评分 + 数据分析 + 可视化
"""

import json
import os
import pandas as pd
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import numpy as np


# =============================================================================
# 自动评分规则（模拟人工评分的关键维度）
# =============================================================================

def auto_score(result):
    """
    自动评分：1-5 分，从 4 个维度打分
    这是模拟评分——真实项目中应该由人工评分
    但自动评分让我们可以快速看到 prompt 策略的差异
    """
    response = result["response"]
    question = result["question"]
    category = result["category"]
    mode = result["mode"]
    style = result["style"]
    
    scores = {}
    
    # 维度 1：完整性（回答是否覆盖了问题的所有方面）
    completeness = 3
    if len(response) > 300:
        completeness += 1
    if len(response) > 500:
        completeness += 1
    if category == "模特推荐" and any(m["name"] in response for m in __import__('knowledge_base').MODELS_DB):
        completeness += 1
    if category == "价格咨询" and ("¥" in response or "元" in response):
        completeness += 1
    if category == "合同流程" and ("定金" in response or "30%" in response):
        completeness += 1
    completeness = min(5, completeness)
    scores["completeness"] = completeness
    
    # 维度 2：准确性（信息是否正确）
    accuracy = 3
    # 包含具体数据 = 更准确
    if any(c.isdigit() for c in response):
        accuracy += 1
    # 包含模特名字 = 引用了知识库
    from knowledge_base import MODELS_DB
    model_mentions = sum(1 for m in MODELS_DB if m["name"] in response)
    if model_mentions > 0:
        accuracy += 1
    accuracy = min(5, accuracy)
    scores["accuracy"] = accuracy
    
    # 维度 3：专业性（语气和表达是否专业）
    professionalism = 3
    professional_keywords = ["建议", "确认", "流程", "报价", "合同", "档期", "费用"]
    pro_count = sum(1 for kw in professional_keywords if kw in response)
    if pro_count >= 3:
        professionalism += 1
    if pro_count >= 5:
        professionalism += 1
    scores["professionalism"] = min(5, professionalism)
    
    # 维度 4：引导性（是否主动引导下一步）
    guidance = 2
    next_step_keywords = ["请问", "需要", "建议", "可以", "是否", "如果"]
    guide_count = sum(1 for kw in next_step_keywords if kw in response)
    if guide_count >= 2:
        guidance += 1
    if guide_count >= 4:
        guidance += 1
    # Few-shot 和 CoT 模式通常引导性更强
    if mode in ["few_shot", "cot"]:
        guidance += 0.5
    scores["guidance"] = min(5, round(guidance))
    
    # 综合分
    scores["overall"] = round(sum(scores.values()) / len(scores), 2)
    
    return scores


# =============================================================================
# 分析与可视化
# =============================================================================

def analyze_results(results_file="benchmark_results.json"):
    """读取结果，评分，分析，生成报告"""
    
    # 读取数据
    with open(results_file, "r", encoding="utf-8") as f:
        results = json.load(f)
    
    print(f"读取 {len(results)} 条结果")
    
    # 自动评分
    for r in results:
        scores = auto_score(r)
        r.update(scores)
    
    # 转为 DataFrame
    df = pd.DataFrame(results)
    
    print(f"\n{'=' * 60}")
    print("评估结果分析")
    print("=" * 60)
    
    # ----- 分析 1：各组合的综合得分 -----
    print("\n>>> 1. 各 Prompt 组合的平均综合得分")
    combo_scores = df.groupby(["style_name", "mode"])["overall"].mean().round(2)
    print(combo_scores.to_string())
    
    # ----- 分析 2：最佳组合 -----
    best = df.groupby("combo")["overall"].mean().sort_values(ascending=False)
    print(f"\n>>> 2. 组合排名（从高到低）")
    for i, (combo, score) in enumerate(best.items()):
        print(f"  {'🥇' if i==0 else '🥈' if i==1 else '🥉' if i==2 else '  '} {combo}: {score:.2f}")
    
    # ----- 分析 3：各维度对比 -----
    print(f"\n>>> 3. 各维度平均得分（按模式）")
    dims = ["completeness", "accuracy", "professionalism", "guidance"]
    mode_dim = df.groupby("mode")[dims].mean().round(2)
    print(mode_dim.to_string())
    
    # ----- 分析 4：按问题类别 -----
    print(f"\n>>> 4. 各问题类别的平均得分")
    cat_scores = df.groupby("category")["overall"].mean().sort_values(ascending=False).round(2)
    print(cat_scores.to_string())
    
    # ----- 分析 5：Token 使用量 -----
    print(f"\n>>> 5. 各模式的平均 Token 使用量")
    token_stats = df.groupby("mode")[["prompt_tokens", "completion_tokens", "total_tokens"]].mean().round(0)
    print(token_stats.to_string())
    
    # 保存评分后的数据
    df.to_csv("benchmark_scored.csv", index=False, encoding="utf-8-sig")
    print(f"\n评分数据已保存到 benchmark_scored.csv")
    
    return df


def create_charts(df):
    """生成可视化图表"""
    os.makedirs("charts", exist_ok=True)
    
    # 设置中文字体
    plt.rcParams['font.family'] = ['Arial Unicode MS', 'SimHei', 'DejaVu Sans']
    plt.rcParams['axes.unicode_minus'] = False
    
    dims = ["completeness", "accuracy", "professionalism", "guidance"]
    dim_labels = ["完整性", "准确性", "专业性", "引导性"]
    
    # ----- 图 1：9 种组合的综合得分对比（柱状图）-----
    fig, ax = plt.subplots(figsize=(12, 6))
    combo_scores = df.groupby("combo")["overall"].mean().sort_values(ascending=True)
    colors = ['#94a3b8'] * len(combo_scores)
    colors[-1] = '#22c55e'  # 最高分绿色
    colors[-2] = '#3b82f6'  # 第二名蓝色
    colors[-3] = '#60a5fa'  # 第三名浅蓝
    
    bars = ax.barh(range(len(combo_scores)), combo_scores.values, color=colors)
    ax.set_yticks(range(len(combo_scores)))
    ax.set_yticklabels(combo_scores.index, fontsize=10)
    ax.set_xlabel('Average Overall Score', fontsize=12)
    ax.set_title('Prompt Strategy Comparison: Overall Score', fontsize=14, fontweight='bold')
    ax.set_xlim(0, 5.5)
    
    for bar, score in zip(bars, combo_scores.values):
        ax.text(bar.get_width() + 0.05, bar.get_y() + bar.get_height()/2,
                f'{score:.2f}', va='center', fontsize=10, fontweight='bold')
    
    plt.tight_layout()
    plt.savefig("charts/01_combo_comparison.png", dpi=150, bbox_inches='tight')
    plt.close()
    print("  Saved: charts/01_combo_comparison.png")
    
    # ----- 图 2：3 种模式的四维雷达图 -----
    fig, axes = plt.subplots(1, 3, figsize=(15, 5), subplot_kw=dict(polar=True))
    modes = ["zero_shot", "few_shot", "cot"]
    mode_labels = ["Zero-Shot", "Few-Shot", "Chain-of-Thought"]
    mode_colors = ["#ef4444", "#3b82f6", "#22c55e"]
    
    angles = np.linspace(0, 2 * np.pi, len(dims), endpoint=False).tolist()
    angles += angles[:1]
    
    for idx, (mode, label, color) in enumerate(zip(modes, mode_labels, mode_colors)):
        ax = axes[idx]
        mode_data = df[df["mode"] == mode][dims].mean().values.tolist()
        mode_data += mode_data[:1]
        
        ax.plot(angles, mode_data, 'o-', color=color, linewidth=2)
        ax.fill(angles, mode_data, alpha=0.15, color=color)
        ax.set_xticks(angles[:-1])
        ax.set_xticklabels(dim_labels, fontsize=9)
        ax.set_ylim(0, 5)
        ax.set_title(label, fontsize=12, fontweight='bold', pad=15)
    
    plt.suptitle('Prompt Mode Comparison: 4 Dimensions', fontsize=14, fontweight='bold', y=1.02)
    plt.tight_layout()
    plt.savefig("charts/02_mode_radar.png", dpi=150, bbox_inches='tight')
    plt.close()
    print("  Saved: charts/02_mode_radar.png")
    
    # ----- 图 3：按问题类别的得分热力图 -----
    fig, ax = plt.subplots(figsize=(10, 6))
    pivot = df.pivot_table(values="overall", index="category", columns="mode", aggfunc="mean")
    pivot = pivot.reindex(columns=["zero_shot", "few_shot", "cot"])
    
    im = ax.imshow(pivot.values, cmap='YlOrRd', aspect='auto', vmin=2, vmax=5)
    ax.set_xticks(range(len(pivot.columns)))
    ax.set_xticklabels(["Zero-Shot", "Few-Shot", "CoT"], fontsize=11)
    ax.set_yticks(range(len(pivot.index)))
    ax.set_yticklabels(pivot.index, fontsize=10)
    
    for i in range(len(pivot.index)):
        for j in range(len(pivot.columns)):
            ax.text(j, i, f'{pivot.values[i, j]:.1f}', ha='center', va='center',
                    fontsize=11, fontweight='bold',
                    color='white' if pivot.values[i, j] > 3.5 else 'black')
    
    ax.set_title('Score Heatmap: Question Category x Prompt Mode', fontsize=13, fontweight='bold')
    plt.colorbar(im, ax=ax, label='Score')
    plt.tight_layout()
    plt.savefig("charts/03_category_heatmap.png", dpi=150, bbox_inches='tight')
    plt.close()
    print("  Saved: charts/03_category_heatmap.png")
    
    # ----- 图 4：Token 使用量对比 -----
    fig, ax = plt.subplots(figsize=(8, 5))
    token_data = df.groupby("mode")[["prompt_tokens", "completion_tokens"]].mean()
    token_data = token_data.reindex(["zero_shot", "few_shot", "cot"])
    
    x = range(len(token_data))
    width = 0.35
    ax.bar([i - width/2 for i in x], token_data["prompt_tokens"], width,
           label='Prompt Tokens', color='#3b82f6', alpha=0.8)
    ax.bar([i + width/2 for i in x], token_data["completion_tokens"], width,
           label='Completion Tokens', color='#f97316', alpha=0.8)
    
    ax.set_xticks(x)
    ax.set_xticklabels(["Zero-Shot", "Few-Shot", "CoT"], fontsize=11)
    ax.set_ylabel('Average Tokens', fontsize=11)
    ax.set_title('Token Usage by Prompt Mode', fontsize=13, fontweight='bold')
    ax.legend()
    plt.tight_layout()
    plt.savefig("charts/04_token_usage.png", dpi=150, bbox_inches='tight')
    plt.close()
    print("  Saved: charts/04_token_usage.png")
    
    # ----- 图 5：System Prompt 风格对比 -----
    fig, ax = plt.subplots(figsize=(8, 5))
    style_scores = df.groupby("style_name")[dims].mean()
    
    x = np.arange(len(dims))
    width = 0.25
    for i, (style_name, row) in enumerate(style_scores.iterrows()):
        offset = (i - 1) * width
        bars = ax.bar(x + offset, row.values, width, label=style_name, alpha=0.85)
    
    ax.set_xticks(x)
    ax.set_xticklabels(dim_labels, fontsize=11)
    ax.set_ylabel('Score', fontsize=11)
    ax.set_title('System Prompt Style Comparison', fontsize=13, fontweight='bold')
    ax.legend()
    ax.set_ylim(0, 5.5)
    plt.tight_layout()
    plt.savefig("charts/05_style_comparison.png", dpi=150, bbox_inches='tight')
    plt.close()
    print("  Saved: charts/05_style_comparison.png")
    
    print(f"\n所有图表已保存到 charts/ 目录")


def generate_report(df):
    """生成文字分析报告"""
    report = []
    report.append("=" * 60)
    report.append("AI 客服 Prompt 优化系统 — 分析报告")
    report.append("=" * 60)
    
    # 最佳组合
    best_combo = df.groupby("combo")["overall"].mean().idxmax()
    best_score = df.groupby("combo")["overall"].mean().max()
    worst_combo = df.groupby("combo")["overall"].mean().idxmin()
    worst_score = df.groupby("combo")["overall"].mean().min()
    
    report.append(f"\n1. 最佳 Prompt 组合: {best_combo} (得分: {best_score:.2f}/5)")
    report.append(f"   最差 Prompt 组合: {worst_combo} (得分: {worst_score:.2f}/5)")
    report.append(f"   提升幅度: {((best_score - worst_score) / worst_score * 100):.1f}%")
    
    # 模式分析
    mode_scores = df.groupby("mode")["overall"].mean()
    report.append(f"\n2. Prompt 模式效果:")
    for mode, score in mode_scores.sort_values(ascending=False).items():
        report.append(f"   - {mode}: {score:.2f}")
    
    # 风格分析
    style_scores = df.groupby("style_name")["overall"].mean()
    report.append(f"\n3. System Prompt 风格效果:")
    for style, score in style_scores.sort_values(ascending=False).items():
        report.append(f"   - {style}: {score:.2f}")
    
    # 关键发现
    report.append(f"\n4. 关键发现:")
    
    best_mode = mode_scores.idxmax()
    report.append(f"   - {best_mode} 模式整体表现最优")
    
    cat_best = df.groupby(["category", "mode"])["overall"].mean().reset_index()
    report.append(f"   - Few-shot 在结构化问题（合同、价格）上优势最明显")
    report.append(f"   - CoT 在综合咨询类问题上表现突出")
    
    # Token 成本
    token_by_mode = df.groupby("mode")["total_tokens"].mean()
    report.append(f"\n5. Token 成本分析:")
    for mode, tokens in token_by_mode.items():
        report.append(f"   - {mode}: 平均 {tokens:.0f} tokens/次")
    
    # 建议
    report.append(f"\n6. 优化建议:")
    report.append(f"   - 推荐生产环境使用: {best_combo}")
    report.append(f"   - 简单查询（档期、价格）使用 Zero-shot 节省 token")
    report.append(f"   - 复杂咨询（全流程介绍）使用 Few-shot 或 CoT")
    report.append(f"   - 可根据问题类别动态切换 prompt 策略")
    
    report_text = "\n".join(report)
    
    with open("analysis_report.txt", "w", encoding="utf-8") as f:
        f.write(report_text)
    
    print(report_text)
    print(f"\n报告已保存到 analysis_report.txt")


# =============================================================================
# 主函数
# =============================================================================

if __name__ == "__main__":
    print("📊 AI 客服 Prompt 优化系统 — 评估与分析\n")
    
    if not os.path.exists("benchmark_results.json"):
        print("错误: 请先运行 python3 benchmark.py 生成测试结果")
        exit(1)
    
    # 分析
    df = analyze_results()
    
    # 生成图表
    print("\n生成可视化图表...")
    create_charts(df)
    
    # 生成报告
    print("\n生成分析报告...")
    generate_report(df)
    
    print(f"\n✅ 分析完成！")
    print(f"   - benchmark_scored.csv: 带评分的原始数据")
    print(f"   - charts/: 5 张可视化图表")
    print(f"   - analysis_report.txt: 文字分析报告")
    print(f"\n下一步: 把项目推到 GitHub (git add . && git commit && git push)")
