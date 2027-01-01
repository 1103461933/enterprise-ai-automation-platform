from uuid import uuid4

from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware

from application.api.routes.health import router as health_router
from application.api.routes.documents import router as documents_router
from application.api.routes.extraction import router as extraction_router


def create_app() -> FastAPI:
    app = FastAPI(
        title="Enterprise AI Automation Platform",
        description="Backend API for enterprise financial document automation.",
        version="1.0.0",
    )

    @app.middleware("http")
    async def correlation_id_middleware(request: Request, call_next):
        correlation_id = request.headers.get("X-Correlation-ID")

        if not correlation_id or len(correlation_id) > 128:
            correlation_id = str(uuid4())

        request.state.correlation_id = correlation_id

        response = await call_next(request)
        response.headers["X-Correlation-ID"] = correlation_id

        return response

    app.include_router(health_router)
    app.include_router(documents_router)
    app.include_router(extraction_router)

    return app


app = create_app()
