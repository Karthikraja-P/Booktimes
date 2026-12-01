from fastapi import APIRouter, Request, UploadFile, File, Depends
from ...core.security import owner, admin
from ...services.catalog import BOOKS, COLLECTIONS

router = APIRouter(tags=["catalog"])


@router.get("/api/health")
def health():
    return {"status": "ok", "generation": "manual", "checkout": "disabled"}


@router.get("/api/catalog")
def catalog():
    return {"books": BOOKS, "collections": COLLECTIONS, "pricing_status": "not_finalized"}
