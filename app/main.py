import logging
import time

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from prometheus_fastapi_instrumentator import Instrumentator
from prometheus_fastapi_instrumentator import routing as prom_routing
from starlette.routing import Match, Mount

from .database import Base, engine
from .routers import events, participants, registrations


def _patch_instrumentator_routing() -> None:
    """Support FastAPI 0.162+ _IncludedRouter objects in instrumentator 6.1.0."""
    def _compat_get_route_name(scope, routes, route_name=None):
        for route in routes:
            match, child_scope = route.matches(scope)
            if match == Match.FULL:
                if hasattr(route, "path"):
                    resolved = route.path
                elif hasattr(route, "original_router"):
                    prefix = getattr(getattr(route, "include_context", None), "prefix", "") or ""
                    inner = _compat_get_route_name(scope, route.original_router.routes)
                    return f"{prefix}{inner}" if inner else prefix or None
                else:
                    return None

                child_scope = {**scope, **child_scope}
                if isinstance(route, Mount) and route.routes:
                    child_name = _compat_get_route_name(child_scope, route.routes, resolved)
                    resolved = None if child_name is None else resolved + child_name
                return resolved
            elif match == Match.PARTIAL and route_name is None and hasattr(route, "path"):
                route_name = route.path
        return None

    prom_routing._get_route_name = _compat_get_route_name


_patch_instrumentator_routing()


logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s %(levelname)s [%(name)s] %(message)s",
)
logger = logging.getLogger("eventmanager")


def init_db(max_attempts: int = 5, retry_delay: float = 1.0) -> None:
    """Create database tables, retrying briefly when waiting for PostgreSQL."""
    attempts = 1 if engine.dialect.name == "sqlite" else max_attempts
    for attempt in range(1, attempts + 1):
        try:
            Base.metadata.create_all(bind=engine)
            return
        except Exception as exc:
            if attempt == attempts:
                raise
            logger.warning(
                "Database not ready yet (attempt %s/%s): %s",
                attempt,
                attempts,
                exc,
            )
            time.sleep(retry_delay)


app = FastAPI(
    title="Event Manager API",
    description="A teaching project for Git, Docker, CI/CD, IaC and Observability",
    version="1.0.0"
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

instrumentator = Instrumentator(
    should_group_status_codes=False,
    should_ignore_untemplated=True,
    should_respect_env_var=False,
)
instrumentator.instrument(app).expose(app, endpoint="/metrics")

init_db()


app.include_router(events.router)
app.include_router(participants.router)
app.include_router(registrations.router)


@app.get("/")
def root():
    return {
        "message": "Welcome to Event Manager API"
    }


@app.get("/health")
def health():
    return {"status": "ok"}