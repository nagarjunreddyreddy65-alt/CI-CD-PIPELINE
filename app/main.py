"""
FastAPI Application Entry Point.
Autonomous DevOps: An AI-Driven Approach for Intelligent CI/CD Pipeline Optimization.
"""

import os
from contextlib import asynccontextmanager

from fastapi import FastAPI, Request, status
from fastapi.exceptions import RequestValidationError
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from fastapi.staticfiles import StaticFiles
from sqlalchemy.exc import SQLAlchemyError

from app.api.routes.analysis import router as analysis_router
from app.api.routes.dashboard import router as dashboard_router
from app.api.routes.health import router as health_router
from app.api.routes.plans import router as plans_router
from app.api.routes.predictions import router as predictions_router
from app.api.routes.security import router as security_router
from app.api.routes.simulator import router as simulator_router
from app.api.routes.telemetry import router as telemetry_router
from app.core.config import settings
from app.core.logging import logger
from app.database.session import init_db


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Lifecycle startup and shutdown handler."""
    logger.info("=" * 70)
    logger.info(f"🚀 Starting {settings.PROJECT_NAME}")
    logger.info(f"📌 Environment: {settings.ENVIRONMENT} | Version: {settings.VERSION}")
    logger.info(f"🛡️  Safety Fallback Mode: {settings.STRICT_FALLBACK_MODE}")
    logger.info("=" * 70)

    # Initialize database tables
    try:
        init_db()
        logger.info("✅ Database schema initialized successfully.")
    except (SQLAlchemyError, OSError) as e:
        logger.error(f"❌ Database initialization failed: {e}")
        if settings.ENVIRONMENT == "production":
            raise

    # Reconcile stale uncompleted historical runs
    try:
        from app.database.session import SessionLocal
        from app.optimization.reconciliation import reconcile_stale_runs

        with SessionLocal() as db_session:
            reconciliation_result = reconcile_stale_runs(db_session, stale_threshold_hours=2.0)
            if reconciliation_result["reconciled_count"] > 0:
                logger.info(
                    f"🔄 Startup reconciliation completed: {reconciliation_result['reconciled_count']} "
                    "stale running record(s) safely transitioned to ABORTED."
                )
    except (SQLAlchemyError, OSError, ValueError, RuntimeError) as e:
        logger.warning(f"⚠️ Startup run reconciliation notice: {e}")

    # Initialize and load ML models
    try:
        from app.ml.model_manager import ModelManager

        app.state.model_manager = ModelManager()
        loaded = app.state.model_manager.load_models()
        if loaded:
            logger.info(
                "✅ ML failure and runtime prediction models verified and loaded successfully."
            )
        else:
            logger.info(
                "ℹ️ ML models registry present; running in baseline mode pending certified training."
            )
    except (OSError, ValueError, RuntimeError, KeyError, AttributeError) as e:
        logger.warning(f"⚠️ Model preload notice: {e}")
        app.state.model_manager = None

    # Optional opt-in demo scenario seeding (disabled by default to keep live tables pure)
    if settings.AUTO_SEED_DEMO_RUNS and settings.ENVIRONMENT != "testing":
        try:
            from app.database.seed import ensure_seeded_telemetry
            from app.database.session import SessionLocal

            with SessionLocal() as db_session:
                ensure_seeded_telemetry(db_session)
        except (SQLAlchemyError, OSError, ValueError, RuntimeError) as e:
            logger.warning(f"⚠️ Initial telemetry seed notice: {e}")

    yield

    logger.info("🛑 Autonomous DevOps backend shutting down.")


app = FastAPI(
    title=settings.PROJECT_NAME,
    version=settings.VERSION,
    description=(
        "Autonomous DevOps is an AI-driven CI/CD optimization platform that predicts "
        "pipeline failure risk, estimates execution duration, maps Python AST dependencies, "
        "and produces safe, deterministic test execution plans with strict fallback rules."
    ),
    lifespan=lifespan,
    docs_url="/docs",
    redoc_url="/redoc",
)

# -----------------------------------------------------------------------------
# CORS Middleware
# -----------------------------------------------------------------------------
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.CORS_ORIGINS,
    allow_credentials=True,
    allow_methods=["GET", "POST", "PUT", "DELETE", "OPTIONS"],
    allow_headers=["*"],
)


@app.middleware("http")
async def security_headers_middleware(request: Request, call_next):
    response = await call_next(request)
    response.headers.setdefault("X-Content-Type-Options", "nosniff")
    response.headers.setdefault("X-Frame-Options", "DENY")
    response.headers.setdefault("Referrer-Policy", "strict-origin-when-cross-origin")
    response.headers.setdefault("Permissions-Policy", "geolocation=(), microphone=(), camera=()")
    if request.url.path.startswith("/api/"):
        response.headers.setdefault("Cache-Control", "no-store")
    return response


# -----------------------------------------------------------------------------
# Global Validation Exception Handler
# -----------------------------------------------------------------------------
@app.exception_handler(RequestValidationError)
async def validation_exception_handler(request: Request, exc: RequestValidationError):
    errors = []
    for err in exc.errors():
        field_loc = " -> ".join(str(part) for part in err.get("loc", []))
        errors.append(
            {
                "field": field_loc,
                "message": err.get("msg"),
                "type": err.get("type"),
            }
        )

    return JSONResponse(
        status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
        content={
            "success": False,
            "error": "Request validation failed",
            "details": errors,
        },
    )


@app.exception_handler(Exception)
async def global_exception_handler(request: Request, exc: Exception):
    logger.exception(f"Unhandled exception on {request.method} {request.url.path}")
    return JSONResponse(
        status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
        content={
            "success": False,
            "error": "Internal server error",
        },
    )


# -----------------------------------------------------------------------------
# Root Information Endpoint
# -----------------------------------------------------------------------------
@app.get("/", tags=["Root"])
def read_root():
    """Root endpoint returning service identity, documentation links, and operational status."""
    return {
        "project": settings.PROJECT_NAME,
        "version": settings.VERSION,
        "status": "ONLINE",
        "documentation": "/docs",
        "dashboard": "/dashboard",
        "api_v1_health": f"{settings.API_V1_PREFIX}/health",
        "api_v1_ready": f"{settings.API_V1_PREFIX}/ready",
    }


# -----------------------------------------------------------------------------
# Static Files & Web Dashboard Mounting
# -----------------------------------------------------------------------------
static_dir = os.path.abspath(os.path.join(os.path.dirname(__file__), "static"))
os.makedirs(static_dir, exist_ok=True)
app.mount("/static", StaticFiles(directory=static_dir), name="static")

# -----------------------------------------------------------------------------
# Router Registration
# -----------------------------------------------------------------------------
app.include_router(health_router, prefix=settings.API_V1_PREFIX)
app.include_router(analysis_router, prefix=settings.API_V1_PREFIX)
app.include_router(predictions_router, prefix=settings.API_V1_PREFIX)
app.include_router(plans_router, prefix=settings.API_V1_PREFIX)
app.include_router(security_router, prefix=settings.API_V1_PREFIX)
app.include_router(simulator_router, prefix=settings.API_V1_PREFIX)
app.include_router(telemetry_router, prefix=settings.API_V1_PREFIX)
app.include_router(dashboard_router)


if __name__ == "__main__":
    import uvicorn

    uvicorn.run("app.main:app", host=settings.HOST, port=settings.PORT, reload=settings.DEBUG)
