from app.core.config import get_settings
import logging

_logger = logging.getLogger(__name__)

class ModelRouter:
    def __init__(self) -> None:
        self.settings = get_settings()

    def select_model(self, prompt: str, use_case: str) -> tuple[str, str]:
        prompt_len = len(prompt)

        if use_case == "reasoning":
            _logger.info(f"{self.settings.model_reasoning} was selected")
            return self.settings.model_reasoning, "reasoning use_case requested"

        if use_case == "code":
            _logger.info(f"{self.settings.model_general} was selected")
            return self.settings.model_general, "code use_case routed to general model"

        if prompt_len < 180:
            _logger.info(f"{self.settings.model_fast} was selected")
            return self.settings.model_fast, "short prompt routed to fast model"

        if prompt_len > 1200:
            _logger.info(f"{self.settings.model_reasoning} was selected")
            return self.settings.model_reasoning, "long prompt routed to reasoning model"

        return self.settings.model_general, "default general model"
