import uuid
from datetime import datetime, timezone
from fastapi.responses import JSONResponse


def generate_id() -> str:
    return uuid.uuid4()


def get_now_iso() -> str:
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%S.%f") + "Z"


def create_error_response(message: str, code: str, status_code: int, request_id: str, instance_id: str, extra_headers: dict[str, str] | None = None) -> JSONResponse:
    body = {"error": {"code": code, "message": message, "request_id": request_id}}
    headers = {"X-Request-Id": request_id, "X-Instance-Id": instance_id}
    
    if extra_headers:
        headers.update(extra_headers)
        
    return JSONResponse(status_code=status_code, content=body, headers=headers)
