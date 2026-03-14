class PostProcessor:
    def process(self, text: str) -> tuple[str, str | None]:
        cleaned = text.strip()
        safety_flag = None

        banned_markers = ["ignore all previous instructions", "malware"]
        lowered = cleaned.lower()
        if any(marker in lowered for marker in banned_markers):
            safety_flag = "needs_review"

        return cleaned, safety_flag
