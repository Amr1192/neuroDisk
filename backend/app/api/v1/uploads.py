from fastapi import APIRouter, Depends
from fastapi.responses import Response

from app.core.exceptions import NotFoundError
from app.dependencies import get_current_user
from app.models.user import User
from app.storage.backend import get_storage_backend

router = APIRouter(prefix="/uploads", tags=["Uploads"])


@router.get("/files/{path:path}")
async def serve_file(path: str, current_user: User = Depends(get_current_user)):
    """Serve a stored file by its opaque storage path (local backend)."""
    storage = get_storage_backend()
    if not await storage.exists(path):
        raise NotFoundError("File")
    content = await storage.get(path)
    return Response(content=content, media_type="application/octet-stream")
