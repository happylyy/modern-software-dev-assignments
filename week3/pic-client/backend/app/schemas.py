from pydantic import BaseModel, Field


class ScreenshotRequest(BaseModel):
    url: str = Field(min_length=1, max_length=2048)


class ErrorResponse(BaseModel):
    code: str
    message: str
