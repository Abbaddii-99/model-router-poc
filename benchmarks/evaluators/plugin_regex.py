from benchmarks.evaluators.registry import register
import re


class RegexEvaluator:
    def __init__(self, task):
        self.task = task
        self.config = task["evaluation"]["config"]

    def evaluate(self, model_output):
        patterns = self.config.get("patterns", [])
        must_match_all = self.config.get("must_match_all", True)

        results = []
        matched = 0

        for p in patterns:
            flags = 0
            if p.get("case_insensitive", False):
                flags |= re.IGNORECASE
            if p.get("multiline", False):
                flags |= re.MULTILINE
            if p.get("dotall", False):
                flags |= re.DOTALL

            compiled = re.compile(p["pattern"], flags)
            found = bool(compiled.search(model_output))
            results.append({
                "pattern": p["pattern"],
                "description": p.get("description", ""),
                "matched": found
            })
            if found:
                matched += 1

        if must_match_all:
            passed = matched == len(patterns)
            score = int((matched / len(patterns)) * 100) if patterns else 100
        else:
            passed = matched >= self.config.get("min_matches", 1)
            score = int((matched / len(patterns)) * 100) if patterns else 100

        return {
            "score": score,
            "passed": passed,
            "details": f"Matched {matched}/{len(patterns)} patterns",
            "evidence": {
                "pattern_results": results,
                "must_match_all": must_match_all
            }
        }


register("regex_assert", RegexEvaluator)
