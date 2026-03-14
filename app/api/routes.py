from datetime import datetime, timezone

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import text
from sqlalchemy.orm import Session

from app.api.dependencies import get_model_router, get_post_processor, get_prompt_builder, get_inference_service
from app.db.models import LLMRequest, LLMResponse, RequestStatus
from app.db.session import get_db
from app.schemas.chat import AskRequest, AskResponse, RequestDetailResponse
from app.services.inference import OllamaInferenceService
from app.services.postprocess import PostProcessor
from app.services.prompt_builder import PromptBuilder
from app.services.router import ModelRouter

router = APIRouter(prefix="/v1", tags=["llm"])


@router.post("/ask", response_model=AskResponse)
def ask(
    payload: AskRequest,
    db: Session = Depends(get_db),
    inference: OllamaInferenceService = Depends(get_inference_service),
    prompt_builder: PromptBuilder = Depends(get_prompt_builder),
    model_router: ModelRouter = Depends(get_model_router),
    post_processor: PostProcessor = Depends(get_post_processor),
) -> AskResponse:

    normalized_prompt:str = prompt_builder.normalize(payload.prompt)
    request_row = LLMRequest(
        raw_prompt=payload.prompt,
        normalized_prompt=normalized_prompt,
        use_case=payload.use_case,
        status=RequestStatus.pending,
    )
    db.add(request_row)
    db.commit()
    db.refresh(request_row)

    try:
        selected_model, route_reason = model_router.select_model(normalized_prompt, payload.use_case)
        request_row.selected_model = selected_model
        request_row.route_reason = route_reason
        request_row.status = RequestStatus.started
        request_row.started_at = datetime.now(timezone.utc)
        db.commit()

        messages = prompt_builder.build_messages(normalized_prompt)
        model_result = inference.generate(
            model=selected_model,
            messages=messages,
            temperature=payload.temperature,
            max_tokens=payload.max_tokens,
        )

        final_output, safety_flag = post_processor.process(model_result["raw_output"])

        response_row = LLMResponse(
            request_id=request_row.id,
            raw_output=model_result["raw_output"],
            final_output=final_output,
            input_tokens=model_result["input_tokens"],
            output_tokens=model_result["output_tokens"],
            latency_ms=model_result["latency_ms"],
            safety_flags=safety_flag,
        )
        db.add(response_row)

        request_row.status = RequestStatus.completed
        request_row.completed_at = datetime.now(timezone.utc)
        db.commit()

        return AskResponse(
            request_id=request_row.id,
            answer=final_output,
            model_used=selected_model,
            route_reason=route_reason,
            latency_ms=model_result["latency_ms"],
        )
    except Exception as exc:
        request_row.status = RequestStatus.failed
        request_row.completed_at = datetime.now(timezone.utc)
        db.commit()
        raise HTTPException(status_code=500, detail=f"request_id={request_row.id} error={exc}") from exc


@router.get("/requests/{request_id}", response_model=RequestDetailResponse)
def get_request(request_id: int, db: Session = Depends(get_db)) -> RequestDetailResponse:
    request_row = db.query(LLMRequest).filter(LLMRequest.id == request_id).first()
    if not request_row:
        raise HTTPException(status_code=404, detail="Request not found")

    response_row = db.query(LLMResponse).filter(LLMResponse.request_id == request_id).first()

    return RequestDetailResponse(
        request_id=request_row.id,
        status=request_row.status.value,
        raw_prompt=request_row.raw_prompt,
        normalized_prompt=request_row.normalized_prompt,
        use_case=request_row.use_case,
        selected_model=request_row.selected_model,
        route_reason=request_row.route_reason,
        created_at=request_row.created_at,
        started_at=request_row.started_at,
        completed_at=request_row.completed_at,
        answer=response_row.final_output if response_row else None,
        raw_output=response_row.raw_output if response_row else None,
        input_tokens=response_row.input_tokens if response_row else None,
        output_tokens=response_row.output_tokens if response_row else None,
        latency_ms=response_row.latency_ms if response_row else None,
        error_message=response_row.error_message if response_row else None,
    )


@router.get("/health")
def health(
    db: Session = Depends(get_db),
    inference: OllamaInferenceService = Depends(get_inference_service),
) -> dict:

    db_ok = False
    ollama_ok = False

    try:
        db.execute(text("SELECT 1"))
        db_ok = True
    except Exception:
        db_ok = False

    try:
        inference.tags()
        ollama_ok = True
    except Exception:
        ollama_ok = False

    return {"db": db_ok, "ollama": ollama_ok, "ok": db_ok and ollama_ok}


@router.get("/models")
def models(inference: OllamaInferenceService = Depends(get_inference_service)) -> dict:
    return inference.tags()
