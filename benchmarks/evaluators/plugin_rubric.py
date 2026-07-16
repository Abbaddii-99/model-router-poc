from benchmarks.evaluators.registry import register
import re


class RubricEvaluator:
    def __init__(self, task):
        self.task = task
        self.config = task["evaluation"]["config"]
        self.rubric = task.get("scoring_rubric", [])

    def evaluate(self, model_output):
        total_points = 0
        max_points = sum(r.get("points", 0) for r in self.rubric)
        details = []

        for criterion in self.rubric:
            condition = criterion.get("condition", "")
            points = criterion.get("points", 0)
            keywords = self._extract_keywords(condition)

            score = self._score_criterion(keywords, model_output, points)
            total_points += score

            if score >= points * 0.5:
                details.append(f"PASS ({score}/{points}): {condition}")
            else:
                details.append(f"FAIL (0/{points}): {condition}")

        score = int((total_points / max_points) * 100) if max_points > 0 else 0

        return {
            "score": score,
            "passed": score >= self.task.get("pass_threshold", 60),
            "details": "; ".join(details),
            "evidence": {
                "total_points": total_points,
                "max_points": max_points,
                "criteria": details
            }
        }

    def _extract_keywords(self, condition):
        stop_words = {"the", "a", "an", "is", "are", "was", "were", "be", "been",
                      "has", "have", "had", "do", "does", "did", "will", "would",
                      "could", "should", "may", "might", "shall", "can", "to", "of",
                      "in", "for", "on", "with", "at", "by", "from", "as", "into",
                      "not", "no", "or", "and", "but", "if", "then", "else", "that",
                      "this", "these", "those", "it", "its", "all", "each", "every",
                      "some", "any", "both", "neither", "either"}
        words = re.findall(r'\b[a-zA-Z_]\w+\b', condition.lower())
        return [w for w in words if w not in stop_words and len(w) > 2]

    def _score_criterion(self, keywords, output, points):
        output_lower = output.lower()
        matches = sum(1 for kw in keywords if kw in output_lower)
        total = max(len(keywords), 1)
        threshold = 0.4 if len(keywords) <= 3 else 0.3
        return points if matches / total >= threshold else 0


register("rubric_auto", RubricEvaluator)
