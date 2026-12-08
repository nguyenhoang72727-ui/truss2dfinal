"""One-process web composition using the same service contracts, without sockets."""

from contextlib import asynccontextmanager

import httpx

from .clients import ModelClient, SceneClient, SolverClient
from .gateway import create_app as create_gateway
from .model_service import create_default_app as create_model
from .scene_service import create_app as create_scene
from .solver_service import create_app as create_solver


def create_app():
    model_http = httpx.AsyncClient(
        transport=httpx.ASGITransport(app=create_model()),
        base_url="http://model",
        trust_env=False,
    )
    solver_http = httpx.AsyncClient(
        transport=httpx.ASGITransport(app=create_solver()),
        base_url="http://solver",
        trust_env=False,
    )
    scene_http = httpx.AsyncClient(
        transport=httpx.ASGITransport(
            app=create_scene(SolverClient(client=solver_http))
        ),
        base_url="http://scene",
        trust_env=False,
    )
    app = create_gateway(ModelClient(client=model_http), SceneClient(client=scene_http))

    @asynccontextmanager
    async def lifespan(_app):
        try:
            yield
        finally:
            await scene_http.aclose()
            await solver_http.aclose()
            await model_http.aclose()

    app.router.lifespan_context = lifespan
    return app
