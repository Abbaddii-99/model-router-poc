# Benchmark Execution Architecture

## Design Goals

- Add new models via config file (zero code changes)
- Add new categories/tasks by dropping JSON files (zero code changes)
- Evaluation methods are pluggable strategies
- Results are deterministic and comparable across runs

---

## 1. Task Schema

Tasks live as individual JSON files in `benchmarks/tasks/<category>/<task_id>.json`.

```json
{
  "id": "code_gen-01",
  "category": "code_gen",
  "name": "fizzbuzz",
  "description": "Generate FizzBuzz function",
  "prompt": "Write a Python function `fizzbuzz(n)` that returns a list of strings...",
  "evaluation": {
    "method": "exact_execution",
    "config": {
      "setup": "pip install pytest",
      "test_cases": [
        {"input": {"n": 15}, "expected": ["1","2","Fizz","4","Buzz","Fizz","7","8","Fizz","Buzz","11","Fizz","13","14","FizzBuzz"]}
      ],
      "timeout_s": 30
    }
  },
  "scoring_rubric": [
    {"condition": "All test cases pass", "points": 60},
    {"condition": "Correct loop structure", "points": 20},
    {"condition": "Correct string conversion", "points": 20}
  ],
  "pass_threshold": 60,
  "dependencies": ["python3"]
}
```

### Supported evaluation methods (extensible via registry):

| method | description | evaluator plugin |
|---|---|---|
| `exact_execution` | Run code against test cases, assert output match | plugin_exact_exec.py |
| `diff_match` | Compare output string to reference via diff | plugin_diff.py |
| `manual_review` | Human review against rubric JSON | plugin_manual.py |
| `regex_assert` | Check output contains expected patterns | plugin_regex.py |
| `compile_check` | Verify code compiles (syntax/type check) | plugin_compile.py |
| `test_execution` | Run generated pytest suite against reference | plugin_tests.py |

---

## 2. Runner

```
benchmarks/
├── run.py                  # entry point
├── runner.py               # orchestrator
├── models/
│   └── models.json         # model registry config
├── tasks/
│   ├── code_gen/
│   │   ├── code_gen-01.json
│   │   ├── code_gen-02.json
│   │   └── code_gen-03.json
│   ├── debug/
│   │   ├── debug-01.json
│   │   └── ...
│   └── .../
├── evaluators/
│   ├── registry.py          # plugin loader
│   ├── plugin_exact_exec.py
│   ├── plugin_diff.py
│   ├── plugin_regex.py
│   └── plugin_manual.py
├── storage/
│   └── store.py             # results persistence
├── reports/
│   └── report.py            # report generator
└── output/
    ├── results/              # per-run result JSONs
    └── reports/              # generated markdown/csv
```

### Model Registry (`models/models.json`)

```json
{
  "models": [
    {
      "name": "deepseek-v4-flash-free",
      "provider": "opencode",
      "interface": "opencode_api",
      "config": {
        "model_id": "opencode/deepseek-v4-flash-free",
        "max_tokens": 4096,
        "temperature": 0.0
      }
    },
    {
      "name": "big-pickle",
      "provider": "openai",
      "interface": "openai_api",
      "config": {
        "model_id": "big-pickle-v1",
        "max_tokens": 4096,
        "temperature": 0.0
      }
    }
  ],
  "execution": {
    "max_retries": 2,
    "timeout_per_task_s": 120,
    "concurrency": 1
  }
}
```

### Runner Flow

```
run.py
  │
  ├─ 1. Load models.json → list of ModelConfig
  ├─ 2. Walk benchmarks/tasks/ → list of Task
  ├─ 3. For each (model, task):
  │      ├─ Call model interface with task.prompt
  │      ├─ Collect model_output
  │      ├─ Lookup evaluator by task.evaluation.method
  │      ├─ evaluator.evaluate(task, model_output) → score
  │      └─ Store score to storage
  ├─ 4. Generate report
  └─ 5. Print summary

Model Interface Layer:
  model.interface(prompt, config) → output
  - Common abstraction: call(prompt) → { text, tokens, latency }
  - Each provider implements the same interface
  - New model type = new provider plugin (no runner changes)
```

---

## 3. Evaluator Plugin System

### Plugin Registry (`evaluators/registry.py`)

```python
# Pseudocode — not implementation
EVALUATORS = {}

def register(name, plugin_class):
    EVALUATORS[name] = plugin_class

def get_evaluator(task):
    method = task["evaluation"]["method"]
    if method not in EVALUATORS:
        raise ValueError(f"Unknown evaluator: {method}")
    return EVALUATORS[method](task)

# Plugins self-register on import
```

### Plugin Interface

Every evaluator plugin implements:

```python
class EvaluatorPlugin:
    def __init__(self, task: dict):
        self.task = task
        self.config = task["evaluation"]["config"]

    def evaluate(self, model_output: str) -> dict:
        """
        Returns:
        {
            "score": 0-100,
            "passed": true/false,
            "details": "Specific feedback on what passed/failed",
            "evidence": { ... }
        }
        """
        pass
```

### Adding a new evaluation method

Drop a new file in `evaluators/plugin_<name>.py` that registers itself:

```python
from registry import register

class PluginManualReview:
    ...  # implements evaluate()

register("manual_review", PluginManualReview)
```

No changes to runner, no changes to existing code.

---

## 4. Storage

### Schema (`output/results/<run_id>/results.json`)

```json
{
  "run_id": "2026-07-15_benchmark_v1",
  "timestamp": "2026-07-15T10:00:00Z",
  "models_tested": ["deepseek-v4-flash-free", "big-pickle"],
  "categories": ["code_gen", "debug", "refactor", "code_review", "arch_design"],
  "results": [
    {
      "task_id": "code_gen-01",
      "model": "deepseek-v4-flash-free",
      "score": 92,
      "passed": true,
      "details": "All 3 test cases passed",
      "latency_ms": 2340,
      "tokens_used": 450,
      "model_output": "def fizzbuzz(n): ...",
      "evaluation_evidence": { "test_case_results": [...], "errors": [] }
    }
  ],
  "summary": {
    "deepseek-v4-flash-free": {
      "overall_score": 82.4,
      "category_scores": {
        "code_gen": 91.0,
        "debug": 85.0,
        ...
      }
    }
  }
}
```

### Per-run directory structure

```
output/
└── results/
    └── 2026-07-15_benchmark_v1/
        ├── results.json              # full results
        ├── per_task/
        │   ├── code_gen-01_deepseek-v4-flash-free.json
        │   └── ...
        └── artifacts/
            ├── code_gen-01_deepseek-v4-flash-free_output.py
            └── ...
```

---

## 5. Report Generator

### Output formats

| format | file | purpose |
|---|---|---|
| Markdown | `output/reports/<run_id>.md` | Human-readable summary |
| CSV | `output/reports/<run_id>.csv` | Spreadsheet analysis |
| JSON | `output/results/<run_id>/results.json` | Machine consumption |

### Report sections (Markdown)

```
# Benchmark Report — <run_id>

## Summary
| Model | Overall | code_gen | debug | refactor | ... |
|---|---|---|---|---|---|
| Model A | 85.2 | 90 | 82 | 78 | ... |
| Model B | 72.1 | 65 | 80 | 70 | ... |

## Category Breakdown
### code_gen
| Task | Model A | Model B | ... |
|---|---|---|---|
| fizzbuzz | 100 ✅ | 80 ✅ | ... |
| reverse_linked_list | 90 ✅ | 60 ⚠️ | ... |
| csv_parser | 80 ✅ | 55 ❌ | ... |

## Pass/Fail Summary
- Total tasks: 45
- Tasks passed: 38
- Tasks failed: 7
- Average score: 78.4

## Insights
- Model A excels at code_gen (avg 90) but weak at research (avg 55)
- Model B is consistent across all categories (70-80 range)
```

---

## Extensibility Summary

| What to add | Where to add | Code changes |
|---|---|---|
| New model | `models/models.json` | None |
| New task | `benchmarks/tasks/<category>/<task_id>.json` | None |
| New category | `benchmarks/tasks/<new_category>/<task>.json` | None |
| New evaluation method | `evaluators/plugin_<name>.py` | None |
| New report format | `reports/<format>.py` | None |
| New model provider | `providers/provider_<name>.py` + register in config | Provider plugin only |

---

## Directory Structure (Final)

```
benchmarks/
├── run.py
├── runner.py
├── models/
│   └── models.json
├── tasks/
│   ├── code_gen/
│   │   ├── code_gen-01.json
│   │   ├── code_gen-02.json
│   │   └── code_gen-03.json
│   ├── debug/
│   ├── refactor/
│   ├── code_review/
│   ├── arch_design/
│   ├── doc_gen/
│   ├── test_gen/
│   ├── explain/
│   ├── plan/
│   ├── research/
│   ├── evaluation/
│   ├── decision_making/
│   ├── tool_usage/
│   ├── long_context/
│   └── agent_execution/
├── evaluators/
│   ├── __init__.py
│   ├── registry.py
│   ├── plugin_exact_exec.py
│   ├── plugin_diff.py
│   ├── plugin_regex.py
│   ├── plugin_compile.py
│   ├── plugin_tests.py
│   └── plugin_manual.py
├── providers/
│   ├── __init__.py
│   ├── registry.py
│   ├── provider_opencode.py
│   └── provider_openai.py
├── storage/
│   └── store.py
├── reports/
│   └── report.py
└── output/
    ├── results/
    └── reports/
```
