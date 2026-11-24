import uuid
from datetime import datetime, timezone
from fastapi.responses import JSONResponse


def generate_id() -> str:
    return uuid.uuid4()


def get_now_iso() -> str:
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def create_error_response(message: str, code: str, status_code: int, request_id: str) -> JSONResponse:
    body = {"error": {"code": code, "message": message, "request_id": request_id}}
    return JSONResponse(status_code=status_code, content=body, headers={"X-Request-Id": request_id})
