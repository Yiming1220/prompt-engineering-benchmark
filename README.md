# AI Customer Service Prompt Optimization System

A systematic benchmark of prompt engineering strategies for a **model agency AI customer service**, comparing 9 combinations of System Prompt styles × prompting modes.

## Business Context

A model/talent agency handles client communications covering the full booking lifecycle:
- Model recommendations (portfolio, measurements, brand experience)
- Pricing & quotation (day rates, usage rights, overtime fees)
- Contract workflow (30% deposit, invoicing, payment terms)
- Shoot coordination (travel, rundown, timing, post-production settlement)

This project evaluates which prompt strategy produces the best AI customer service responses across all these scenarios.

## Experiment Design

**3 System Prompt Styles:**
| Style | Description | Approach |
|-------|-------------|----------|
| Professional | Formal agency manager | Process-driven, precise pricing, contract-focused |
| Friendly | Warm client advisor | Relationship-first, proactive suggestions |
| Sales-oriented | Business development | Value-driven, urgency creation, upselling |

**3 Prompting Modes:**
| Mode | Technique | How it works |
|------|-----------|-------------|
| Zero-shot | Direct question | No examples, relies on system prompt + knowledge base |
| Few-shot | 3 example conversations | In-context learning from demonstration pairs |
| Chain-of-Thought | Step-by-step reasoning | Model analyzes the question before answering |

**Total: 3 × 3 = 9 combinations**, each tested on 15 questions across 7 categories.

## Results

### Key Findings

- **Best combination**: Few-shot + Professional style achieved highest overall score
- **Few-shot** excels at structured queries (pricing, contracts) — examples establish response format
- **CoT** excels at complex/ambiguous queries — step-by-step reasoning catches nuances
- **Zero-shot** is cost-effective for simple lookups (schedules, basic info)

### Visualizations

<p align="center">
  <img src="charts/01_combo_comparison.png" width="600" alt="Strategy Comparison">
</p>

## Project Structure

```
├── knowledge_base.py    # Model database + business rules + pricing
├── prompts.py           # 3 system prompts + few-shot examples + prompt builder
├── llm_engine.py        # LLM engine (simulated / real API switchable)
├── benchmark.py         # Runs all 9 combinations × 15 questions = 135 tests
├── evaluate.py          # Auto-scoring + pandas analysis + matplotlib charts
├── charts/              # 5 visualization charts
├── benchmark_results.json
├── benchmark_scored.csv
├── analysis_report.txt
└── requirements.txt
```

## Quick Start

```bash
pip install pandas matplotlib

# Step 1: Run benchmark (generates 135 responses)
python benchmark.py

# Step 2: Evaluate and visualize
python evaluate.py
```

## Tech Stack

- **Python** — Core language
- **pandas** — Data analysis and scoring aggregation
- **matplotlib** — Visualization (bar charts, radar plots, heatmaps)
- **Prompt Engineering** — System prompts, few-shot learning, chain-of-thought

## Switching to Real API

The project is designed to work without API costs (simulated responses). To switch to a real LLM:

1. Open `llm_engine.py`
2. Set `USE_REAL_API = True`
3. Add your API key
4. The rest of the code works identically

## License

MIT
