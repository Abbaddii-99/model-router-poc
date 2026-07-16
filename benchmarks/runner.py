import json
import os
from benchmarks.providers.registry import discover_providers, get_provider
from benchmarks.evaluators.registry import discover_evaluators, get_evaluator
from benchmarks.storage.store import save_result, merge_results, generate_run_id, DEFAULT_OUTPUT_DIR
from benchmarks.reports import report


TASKS_DIR = os.path.join(os.path.dirname(__file__), "tasks")
MODELS_FILE = os.path.join(os.path.dirname(__file__), "models", "models.json")


def load_models():
    with open(MODELS_FILE) as f:
        data = json.load(f)
    return data["models"], data["execution"]


def load_tasks():
    tasks = []
    categories = set()
    for root, dirs, files in os.walk(TASKS_DIR):
        for fname in sorted(files):
            if fname.endswith(".json"):
                path = os.path.join(root, fname)
                with open(path) as f:
                    task = json.load(f)
                tasks.append(task)
                categories.add(task["category"])
    return tasks, sorted(categories)


def run_benchmark(model_subset=None):
    discover_providers()
    discover_evaluators()

    models, exec_config = load_models()
    tasks, categories = load_tasks()

    if model_subset:
        models = [m for m in models if m["name"] in model_subset]

    run_id = generate_run_id()
    models_tested = [m["name"] for m in models]
    all_results = []
    passed_count = 0
    failed_count = 0
    category_scores = {m["name"]: {} for m in models}
    overall_scores = {m["name"]: 0 for m in models}

    print(f"Run ID: {run_id}")
    print(f"Models: {models_tested}")
    print(f"Categories: {categories}")
    print(f"Total tasks: {len(tasks)}")
    print()

    for model in models:
        model_name = model["name"]
        print(f"--- Evaluating: {model_name} ---")
        model["execution"] = exec_config
        provider = get_provider(model)
        model_cat_scores = {}

        for cat in categories:
            cat_tasks = [t for t in tasks if t["category"] == cat]
            cat_total = 0

            for task in cat_tasks:
                print(f"  [{task['id']}] ", end="", flush=True)

                try:
                    response = provider.call(task["prompt"], task_id=task["id"])
                    model_output = response["text"]
                    latency = response["latency_ms"]
                    tokens = response["tokens"]

                    evaluator = get_evaluator(task)
                    result = evaluator.evaluate(model_output)

                    score = result["score"]
                    passed = result["passed"]
                    details = result["details"]
                    evidence = result["evidence"]

                    if passed:
                        passed_count += 1
                    else:
                        failed_count += 1

                    cat_total += score

                    entry = {
                        "task_id": task["id"],
                        "category": cat,
                        "model": model_name,
                        "score": score,
                        "passed": passed,
                        "details": details
                    }
                    all_results.append(entry)

                    save_result(
                        run_id, task, model_name, score, passed, details,
                        latency, tokens, model_output, evidence, None
                    )

                    icon = "PASS" if passed else "FAIL"
                    print(f"{score} ({icon})")

                except Exception as e:
                    print(f"ERROR: {e}")
                    failed_count += 1
                    all_results.append({
                        "task_id": task["id"],
                        "category": cat,
                        "model": model_name,
                        "score": 0,
                        "passed": False,
                        "details": str(e)
                    })

            if cat_tasks:
                model_cat_scores[cat] = cat_total / len(cat_tasks)

        category_scores[model_name] = model_cat_scores
        if model_cat_scores:
            overall_scores[model_name] = sum(model_cat_scores.values()) / len(model_cat_scores)
        else:
            overall_scores[model_name] = 0

        print()

    merge_results(run_id, all_results, models_tested, list(categories), category_scores, overall_scores)
    report.generate(run_id, models_tested, list(categories), category_scores, overall_scores, all_results, passed_count, failed_count)

    print("=== Summary ===")
    for m in sorted(models_tested, key=lambda x: overall_scores[x], reverse=True):
        print(f"  {m}: {overall_scores[m]:.1f}")
    print(f"\nPassed: {passed_count} | Failed: {failed_count}")
    print(f"Report: {DEFAULT_OUTPUT_DIR}/reports/{run_id}.md")

    return {
        "run_id": run_id,
        "models_tested": models_tested,
        "overall_scores": overall_scores,
        "category_scores": category_scores,
        "passed": passed_count,
        "failed": failed_count
    }
