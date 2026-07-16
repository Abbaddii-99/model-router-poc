from benchmarks.evaluators.registry import register
import difflib


class DiffEvaluator:
    def __init__(self, task):
        self.task = task
        self.config = task["evaluation"]["config"]

    def evaluate(self, model_output):
        expected = self.config.get("expected_output", "")
        model_lines = model_output.strip().splitlines()
        expected_lines = expected.strip().splitlines()

        matcher = difflib.SequenceMatcher(None, model_lines, expected_lines)
        ratio = matcher.ratio()

        score = int(ratio * 100)
        diff = list(difflib.unified_diff(expected_lines, model_lines, fromfile="expected", tofile="got", lineterm=""))

        return {
            "score": score,
            "passed": score >= self.task.get("pass_threshold", 60),
            "details": f"Match ratio: {ratio:.2%}",
            "evidence": {
                "similarity_ratio": ratio,
                "diff": "\n".join(diff[:50])
            }
        }


register("diff_match", DiffEvaluator)
