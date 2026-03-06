from __future__ import annotations

from fastapi import APIRouter, BackgroundTasks, HTTPException
from fastapi.responses import JSONResponse

from app.container import orchestrator, run_registry, storage
from app.schemas.report import HistoryResponse
from app.schemas.requests import AnalyzeRequest, AnalyzeResponse, JobStatusResponse
from app.utils.ids import generate_run_id

router = APIRouter()


@router.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok"}


@router.post("/analyze", response_model=AnalyzeResponse)
def analyze(payload: AnalyzeRequest, background_tasks: BackgroundTasks) -> AnalyzeResponse:
    run_id = generate_run_id(payload.ticker)
    run_registry.set_status(run_id, "queued")
    background_tasks.add_task(orchestrator.run_analysis, run_id, payload.ticker, payload.days)
    return AnalyzeResponse(run_id=run_id, status="queued")


@router.get("/report/{run_id}")
def get_report(run_id: str):
    report = storage.load_report(run_id)
    if report is not None:
        return report

    status = run_registry.get_status(run_id)
    if status in {"queued", "running"}:
        return JSONResponse(status_code=202, content=JobStatusResponse(run_id=run_id, status="queued").model_dump())
    if status == "failed":
        return JSONResponse(
            status_code=500,
            content=JobStatusResponse(run_id=run_id, status="failed", error=run_registry.get_error(run_id)).model_dump(),
        )

    raise HTTPException(status_code=404, detail=f"Run {run_id} not found")


@router.get("/history", response_model=HistoryResponse)
def history() -> HistoryResponse:
    items = storage.list_history(limit=100)
    return HistoryResponse(items=items)


@router.get("/report/{run_id}/sources")
def report_sources(run_id: str):
    sources = storage.load_sources(run_id)
    if sources is None:
        raise HTTPException(status_code=404, detail=f"Sources for run {run_id} not found")
    return sources
