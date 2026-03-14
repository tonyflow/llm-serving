from app.core.config import get_settings


class PromptBuilder:
    def __init__(self) -> None:
        self.settings = get_settings()

    def normalize(self, raw_prompt: str) -> str:
        return " ".join(raw_prompt.strip().split())

    def build_messages(self, normalized_prompt: str) -> list[dict[str, str]]:
        return [
            {"role": "system", "content": self.settings.default_system_prompt},
            {"role": "user", "content": normalized_prompt},
        ]
