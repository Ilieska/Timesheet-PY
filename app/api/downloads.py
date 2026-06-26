from fastapi import APIRouter
from fastapi.responses import FileResponse

router = APIRouter(prefix="/downloads", tags=["downloads"])


@router.get("/rules")
async def download_rules():
    return FileResponse(
        "app/static/rules.pdf", media_type="application/pdf", filename="rules.pdf"
    )
