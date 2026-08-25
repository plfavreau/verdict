from fastapi import APIRouter, HTTPException, Request

from backend.api.schemas import RunResponse, SubmitRunRequest

router = APIRouter(prefix="/runs", tags=["runs"])


def _context(request: Request):
    return request.app.state.context


@router.post("", response_model=RunResponse, status_code=202)
async def submit_run(body: SubmitRunRequest, request: Request) -> RunResponse:
    run = await _context(request).submit_run.execute(body.instruction, body.flow)
    return RunResponse.from_domain(run)


@router.get("", response_model=list[RunResponse])
async def list_runs(request: Request) -> list[RunResponse]:
    runs = await _context(request).get_run.list_all()
    return [RunResponse.from_domain(r) for r in runs]


@router.get("/{run_id}", response_model=RunResponse)
async def get_run(run_id: str, request: Request) -> RunResponse:
    run = await _context(request).get_run.execute(run_id)
    if run is None:
        raise HTTPException(status_code=404, detail="run not found")
    return RunResponse.from_domain(run)
