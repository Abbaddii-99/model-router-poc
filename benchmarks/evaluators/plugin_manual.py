from benchmarks.evaluators.registry import register


class ManualReviewEvaluator:
    def __init__(self, task):
        self.task = task
        self.config = task["evaluation"]["config"]

    def evaluate(self, model_output):
        rubric = self.task.get("scoring_rubric", [])
        max_points = sum(r.get("points", 0) for r in rubric)

        return {
            "score": 0,
            "passed": False,
            "details": "Manual review required. Review rubric and assign score.",
            "evidence": {
                "rubric": rubric,
                "max_points": max_points,
                "model_output_preview": model_output[:500],
                "status": "pending_review"
            }
        }


register("manual_review", ManualReviewEvaluator)
