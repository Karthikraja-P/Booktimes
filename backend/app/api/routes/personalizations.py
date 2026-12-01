from fastapi import APIRouter, Request, UploadFile, File, Depends
from ...core.security import owner, admin
from ...models.requests import DraftInput, PreviewInput, ApprovalInput
from ...services.personalization import create_draft, request_identity, approve_identity, owned

router = APIRouter(tags=["personalizations"])


@router.post("/api/personalizations")
def new_draft(payload: DraftInput, request: Request, user=Depends(owner)):
    return create_draft(request.app.state.repo, user, payload.model_dump())


@router.get("/api/personalizations")
def drafts(request: Request, user=Depends(owner)):
    return request.app.state.repo.list("draft", user)


@router.post("/api/generation/preview", status_code=202)
def preview(payload: PreviewInput, request: Request, user=Depends(owner)):
    return request_identity(request.app.state.repo, user, payload.draft_id)


@router.get("/api/generation/jobs/{job_id}")
def job(job_id: str, request: Request, user=Depends(owner)):
    item = owned(request.app.state.repo, job_id, user, "job")
    return {k: item[k] for k in ("id", "draft_id", "state", "output_id", "error")}


@router.post("/api/personalizations/{draft_id}/approve")
def approve(draft_id: str, payload: ApprovalInput, request: Request, user=Depends(owner)):
    return approve_identity(request.app.state.repo, user, draft_id, payload.asset_id)
