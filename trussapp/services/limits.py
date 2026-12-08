"""Small local-app resource limits shared by the HTTP entry points."""

from fastapi.responses import JSONResponse

MAX_BODY_BYTES = 8 * 1024 * 1024
MAX_MODELS = 100


class BodyLimitMiddleware:
    def __init__(self, app, limit=MAX_BODY_BYTES):
        self.app, self.limit = app, limit

    async def __call__(self, scope, receive, send):
        if scope["type"] != "http":
            return await self.app(scope, receive, send)
        chunks, size = [], 0
        while True:
            message = await receive()
            if message["type"] == "http.disconnect":
                return
            chunk = message.get("body", b"")
            size += len(chunk)
            if size > self.limit:
                return await JSONResponse(
                    {"detail": "Request exceeds 8 MiB"}, status_code=413
                )(scope, receive, send)
            chunks.append(chunk)
            if not message.get("more_body", False):
                break
        payload = b"".join(chunks)
        delivered = False

        async def replay():
            nonlocal delivered
            if delivered:
                return await receive()
            delivered = True
            return {"type": "http.request", "body": payload, "more_body": False}

        await self.app(scope, replay, send)


def install_limits(app):
    app.add_middleware(BodyLimitMiddleware)

    @app.exception_handler(ValueError)
    async def invalid_value(request, exc):
        return JSONResponse({"detail": str(exc)}, status_code=400)


def check_model_size(data):
    if not isinstance(data, dict):
        raise ValueError("Model must be an object")
    for key in ("points", "members", "materials", "loads", "supports", "manual"):
        rows = data.get(key, [])
        if not isinstance(rows, list) or any(not isinstance(row, dict) for row in rows):
            raise ValueError(f"{key} must be a list of row objects")
        limit = 300 if key == "points" else 2000
        if len(rows) > limit:
            raise ValueError(f"{key} exceeds {limit} rows")
