from benchmarks.providers.registry import register
from benchmarks.providers.interface import ModelProvider
import urllib.request
import urllib.error
import json
import time


class OpenRouterProvider(ModelProvider):
    def __init__(self, model_config):
        super().__init__(model_config)
        self.api_base = self.api_base or "https://openrouter.ai/api/v1"

    def call(self, prompt, task_id=None):
        url = f"{self.api_base}/chat/completions"
        body = {
            "model": self.model_id,
            "messages": [{"role": "user", "content": prompt}],
            "max_tokens": self.max_tokens,
            "temperature": self.temperature
        }
        headers = {
            "Content-Type": "application/json",
            "Authorization": f"Bearer {self.api_key}",
            "HTTP-Referer": "https://github.com/Abbaddii-99/model-router-poc",
            "X-Title": "Model Router POC"
        }

        for attempt in range(1 + self.max_retries):
            try:
                start = time.time()
                req = urllib.request.Request(
                    url,
                    data=json.dumps(body).encode(),
                    headers=headers,
                    method="POST"
                )
                with urllib.request.urlopen(req, timeout=self.timeout_s) as resp:
                    data = json.loads(resp.read().decode())
                text = data["choices"][0]["message"]["content"]
                tokens = data.get("usage", {}).get("total_tokens", self._count_tokens(text))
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
            req = urllib.request.Request(
                f"{self.api_base}/models",
                headers={"Authorization": f"Bearer {self.api_key}"}
            )
            with urllib.request.urlopen(req, timeout=10) as resp:
                return resp.status == 200
        except Exception:
            return False


register("openrouter", OpenRouterProvider)
