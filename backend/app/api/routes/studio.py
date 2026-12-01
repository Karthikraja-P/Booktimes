from fastapi import APIRouter, Request, UploadFile, File, Depends
from ...core.security import owner, admin
import json
import logging
import time
from fastapi.responses import Response
from ...services.personalization import record, RuleError
from ...services.images import normalize_image, MAX_BYTES
from ...services.studio import build_prompt
from ...repositories.records import Conflict
log = logging.getLogger("booktimes")

router = APIRouter(tags=["studio"])


@router.get("/api/studio/jobs", dependencies=[Depends(admin)])
def studio_jobs(request: Request):
    database = request.app.state.repo
    output = []
    for item in database.list("job"):
        draft = database.get(item["draft_id"])
        if draft:
            output.append(
                {**item, "draft": draft, "prompt": build_prompt(draft)})
    return sorted(output, key=lambda j: j["created_at"], reverse=True)


@router.get("/api/studio/assets/{asset_id}", dependencies=[Depends(admin)])
def studio_asset(asset_id: str, request: Request):
    item = request.app.state.repo.get(asset_id)
    if not item or item["kind"] != "asset":
        raise RuleError("NOT_FOUND", "This asset is unavailable.", 404)
    return Response(request.app.state.storage.get(item["key"]), media_type="image/png", headers={"Content-Disposition": 'attachment; filename="booktimes-reference.png"'})


@router.post("/api/studio/jobs/{job_id}/start", dependencies=[Depends(admin)])
def studio_start(job_id: str, request: Request):
    database = request.app.state.repo
    item = database.get(job_id)
    if not item or item["kind"] != "job":
        raise RuleError("NOT_FOUND", "Task not found.", 404)
    if item["state"] != "queued":
        raise RuleError("INVALID_STATE",
                        "This task has already been started.", 409)
    return database.save({**item, "state": "processing", "started_at": time.time()}, item["version"])


@router.post("/api/studio/jobs/{job_id}/result", dependencies=[Depends(admin)])
async def studio_result(job_id: str, request: Request, file: UploadFile = File(...)):
    database = request.app.state.repo
    item = database.get(job_id)
    if not item or item["kind"] != "job":
        raise RuleError("NOT_FOUND", "Task not found.", 404)
    if item["state"] != "processing":
        raise RuleError("INVALID_STATE",
                        "Start the task before uploading its result.", 409)
    draft = database.get(item["draft_id"])
    if not draft:
        raise RuleError("NOT_FOUND", "Draft has been deleted.", 404)
    normalized = normalize_image(await file.read(MAX_BYTES + 1))
    key = request.app.state.storage.put(normalized)
    asset = database.save(record(
        "asset", item["owner"], key=key, purpose="identity", draft_id=draft["id"]))
    try:
        result = database.save(
            {**item, "state": "completed", "output_id": asset["id"], "completed_at": time.time()}, item["version"])
    except Conflict:
        request.app.state.storage.delete(key)
        database.delete(asset["id"])
        raise
    log.info(json.dumps({"event": "studio_result_uploaded", "job_id": job_id}))
    return result
