from fastapi import APIRouter, HTTPException
from fastapi.responses import Response

from ..schemas import ErrorResponse, ScreenshotRequest
from ..services.screenshot_service import (
    InvalidUrlError,
    ScreenshotTimeoutError,
    TargetUnreachableError,
    capture_screenshot,
)

router = APIRouter(prefix="/api", tags=["screenshot"])


@router.post(
    "/screenshot",
    responses={
        200: {"content": {"image/png": {}}},
        400: {"model": ErrorResponse},
        408: {"model": ErrorResponse},
        422: {"model": ErrorResponse},
        500: {"model": ErrorResponse},
    },
)
async def create_screenshot(payload: ScreenshotRequest) -> Response:
    try:
        result = await capture_screenshot(payload.url)
    except InvalidUrlError as exc:
        raise HTTPException(status_code=400, detail={"code": "INVALID_URL", "message": str(exc)}) from exc
    except ScreenshotTimeoutError as exc:
        raise HTTPException(status_code=408, detail={"code": "TIMEOUT", "message": str(exc)}) from exc
    except TargetUnreachableError as exc:
        raise HTTPException(status_code=422, detail={"code": "UNREACHABLE", "message": str(exc)}) from exc
    except Exception as exc:  # noqa: BLE001
        raise HTTPException(
            status_code=500,
            detail={"code": "INTERNAL_ERROR", "message": "服务暂不可用，请稍后重试"},
        ) from exc

    return Response(
        content=result.image_bytes,
        media_type="image/png",
        headers={"Content-Disposition": f'attachment; filename="{result.filename}"'},
    )
