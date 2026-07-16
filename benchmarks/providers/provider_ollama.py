from benchmarks.providers.registry import register
from benchmarks.providers.interface import ModelProvider
import urllib.request
import urllib.error
import json
import time


class OllamaProvider(ModelProvider):
    def __init__(self, model_config):
        super().__init__(model_config)
        self.api_base = self.api_base or "http://localhost:11434"

    def call(self, prompt, task_id=None):
        url = f"{self.api_base}/api/generate"
        body = {
            "model": self.model_id,
            "prompt": prompt,
            "stream": False,
            "options": {
                "num_predict": self.max_tokens,
                "temperature": self.temperature
            }
        }

        for attempt in range(1 + self.max_retries):
            try:
                start = time.time()
                req = urllib.request.Request(
                    url,
                    data=json.dumps(body).encode(),
                    headers={"Content-Type": "application/json"},
                    method="POST"
                )
                with urllib.request.urlopen(req, timeout=self.timeout_s) as resp:
                    data = json.loads(resp.read().decode())
                text = data.get("response", "")
                tokens = data.get("eval_count", self._count_tokens(text))
                elapsed = int((time.time() - start) * 1000)
                return {"text": text, "tokens": tokens, "latency_ms": elapsed}
            except urllib.error.HTTPError as e:
                if e.code == 429 and attempt < self.max_retries:
                    time.sleep(2 ** attempt)
                    continue
                raise
            except Exception as e:
                if attempt < self.max_retries:
                    time.sleep(1 * (attempt + 1))
                else:
                    raise

    def health_check(self):
        try:
            req = urllib.request.Request(f"{self.api_base}/api/tags")
            with urllib.request.urlopen(req, timeout=10) as resp:
                return resp.status == 200
        except Exception:
            return False


register("ollama", OllamaProvider)
