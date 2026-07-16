import json
import os
import datetime


DEFAULT_OUTPUT_DIR = os.path.join(os.path.dirname(os.path.dirname(__file__)), "output")


def generate_run_id():
    return f"{datetime.date.today()}_benchmark_v1"


def save_result(run_id, task, model_name, score, passed, details, latency_ms, tokens_used, model_output, evaluation_evidence, artifacts_dir):
    result_dir = os.path.join(DEFAULT_OUTPUT_DIR, "results", run_id)
    per_task_dir = os.path.join(result_dir, "per_task")
    os.makedirs(per_task_dir, exist_ok=True)

    entry = {
        "task_id": task["id"],
        "model": model_name,
        "score": score,
        "passed": passed,
        "details": details,
        "latency_ms": latency_ms,
        "tokens_used": tokens_used,
        "model_output": model_output,
        "evaluation_evidence": evaluation_evidence
    }

    task_file = os.path.join(per_task_dir, f"{task['id']}_{model_name.replace(' ', '_')}.json")
    with open(task_file, "w") as f:
        json.dump(entry, f, indent=2, default=str)

    if artifacts_dir:
        import shutil
        task_artifacts = os.path.join(result_dir, "artifacts")
        os.makedirs(task_artifacts, exist_ok=True)
        artifact_path = os.path.join(task_artifacts, f"{task['id']}_{model_name.replace(' ', '_')}")
        if os.path.isdir(artifacts_dir):
            if os.path.exists(artifact_path):
                shutil.rmtree(artifact_path)
            shutil.copytree(artifacts_dir, artifact_path)
        elif os.path.isfile(artifacts_dir):
            shutil.copy2(artifacts_dir, artifact_path)

    return entry


def merge_results(run_id, all_results, models_tested, categories, category_scores, overall_scores):
    result_dir = os.path.join(DEFAULT_OUTPUT_DIR, "results", run_id)
    os.makedirs(result_dir, exist_ok=True)

    summary = {}
    for model_name, cat_scores in category_scores.items():
        summary[model_name] = {
            "overall_score": round(overall_scores.get(model_name, 0), 1),
            "category_scores": {k: round(v, 1) for k, v in cat_scores.items()}
        }

    payload = {
        "run_id": run_id,
        "timestamp": datetime.datetime.utcnow().isoformat() + "Z",
        "models_tested": models_tested,
        "categories": categories,
        "results": all_results,
        "summary": summary
    }

    result_file = os.path.join(result_dir, "results.json")
    with open(result_file, "w") as f:
        json.dump(payload, f, indent=2, default=str)
