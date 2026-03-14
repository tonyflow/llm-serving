from functools import lru_cache

from app.services.postprocess import PostProcessor
from app.services.prompt_builder import PromptBuilder
from app.services.router import ModelRouter
from app.services.inference import OllamaInferenceService

@lru_cache(maxsize=1)
def get_inference_service():
    return OllamaInferenceService()


@lru_cache(maxsize=1)
def get_prompt_builder() -> PromptBuilder:
    return PromptBuilder()


@lru_cache(maxsize=1)
def get_model_router() -> ModelRouter:
    return ModelRouter()


@lru_cache(maxsize=1)
def get_post_processor() -> PostProcessor:
    return PostProcessor()
