import time

import httpx

from app.core.config import get_settings


class OllamaInferenceService:
    def __init__(self) -> None:
        self.settings = get_settings()

    def generate(
        self,
        model: str,
        messages: list[dict[str, str]],
        temperature: float,
        max_tokens: int,
    ) -> dict:
        payload = {
            "model": model,
            "messages": messages,
            "stream": False,
            "options": {
                "temperature": temperature,
                "num_predict": max_tokens,
            },
        }

        start = time.perf_counter()
        with httpx.Client(timeout=90.0) as client:
            resp = client.post(f"{self.settings.ollama_base_url}/api/chat", json=payload)
            resp.raise_for_status()
            data = resp.json()
        latency_ms = int((time.perf_counter() - start) * 1000)

        content = data.get("message", {}).get("content", "")
        input_tokens = int(data.get("prompt_eval_count") or 0)
        output_tokens = int(data.get("eval_count") or 0)

        return {
            "raw_output": content,
            "latency_ms": latency_ms,
            "input_tokens": input_tokens,
            "output_tokens": output_tokens,
        }

    def tags(self) -> dict:
        with httpx.Client(timeout=15.0) as client:
            resp = client.get(f"{self.settings.ollama_base_url}/api/tags")
            resp.raise_for_status()
            return resp.json()
