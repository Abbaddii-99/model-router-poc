import os
import datetime
import csv


DEFAULT_OUTPUT_DIR = os.path.join(os.path.dirname(os.path.dirname(__file__)), "output")


def generate(run_id, models_tested, categories, category_scores, overall_scores, results, passed_count, failed_count):
    report_dir = os.path.join(DEFAULT_OUTPUT_DIR, "reports")
    os.makedirs(report_dir, exist_ok=True)

    _generate_markdown(run_id, models_tested, categories, category_scores, overall_scores, results, passed_count, failed_count, report_dir)
    _generate_csv(run_id, models_tested, categories, category_scores, overall_scores, report_dir)


def _generate_markdown(run_id, models_tested, categories, category_scores, overall_scores, results, passed_count, failed_count, report_dir):
    lines = [f"# Benchmark Report — {run_id}", ""]
    lines.append(f"**Date:** {datetime.date.today()}")
    lines.append(f"**Models tested:** {', '.join(models_tested)}")
    lines.append(f"**Categories:** {len(categories)}")
    total_unique = len(set(r["task_id"] for r in results)) if results else 0
    lines.append(f"**Total tasks:** {total_unique}")
    lines.append(f"**Passed:** {passed_count} | **Failed:** {failed_count}")
    lines.append("")

    lines.append("## Summary")
    header = ["Model", "Overall"] + sorted(categories)
    lines.append("| " + " | ".join(header) + " |")
    lines.append("|" + "|".join(["---"] * len(header)) + "|")

    sorted_models = sorted(models_tested, key=lambda m: overall_scores.get(m, 0), reverse=True)
    for model in sorted_models:
        row = [model, f"{overall_scores.get(model, 0):.1f}"]
        for cat in sorted(categories):
            val = category_scores.get(model, {}).get(cat, None)
            row.append(f"{val:.1f}" if val is not None else "-")
        lines.append("| " + " | ".join(row) + " |")

    lines.append("")
    lines.append("## Category Breakdown")
    for cat in sorted(categories):
        lines.append(f"\n### {cat}")
        cat_results = [r for r in results if r.get("category") == cat]
        if not cat_results:
            continue
        header = ["Task"] + models_tested
        lines.append("| " + " | ".join(header) + " |")
        lines.append("|" + "|".join(["---"] * len(header)) + "|")

        task_ids = sorted(set(r["task_id"] for r in cat_results))
        for tid in task_ids:
            row = [tid]
            for m in models_tested:
                match = [r for r in cat_results if r["task_id"] == tid and r["model"] == m]
                if match:
                    s = match[0]["score"]
                    icon = "✅" if match[0]["passed"] else "❌"
                    row.append(f"{s} {icon}")
                else:
                    row.append("-")
            lines.append("| " + " | ".join(row) + " |")

    content = "\n".join(lines)
    path = os.path.join(report_dir, f"{run_id}.md")
    with open(path, "w") as f:
        f.write(content)


def _generate_csv(run_id, models_tested, categories, category_scores, overall_scores, report_dir):
    path = os.path.join(report_dir, f"{run_id}.csv")
    with open(path, "w", newline="") as f:
        writer = csv.writer(f)
        header = ["Model", "Overall"] + sorted(categories)
        writer.writerow(header)
        for model in models_tested:
            row = [model, overall_scores.get(model, "")]
            for cat in sorted(categories):
                val = category_scores.get(model, {}).get(cat, "")
                row.append(f"{val:.1f}" if val != "" else "")
            writer.writerow(row)
