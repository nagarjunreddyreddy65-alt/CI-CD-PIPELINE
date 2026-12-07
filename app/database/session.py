"""
SQLAlchemy Database Engine and Scoped Session Factory.
Provides seamless fallback between PostgreSQL (production) and SQLite (testing/local).
"""

from collections.abc import Generator
from typing import Any

from sqlalchemy import create_engine, event, inspect, text
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.orm import Session, declarative_base, sessionmaker

from app.core.config import settings
from app.core.logging import logger

Base = declarative_base()


def get_engine():
    """
    Creates an engine connected to PostgreSQL. If PostgreSQL is unreachable
    and SQLITE_FALLBACK_URL is enabled (non-production only), falls back to a local SQLite database.
    In production mode, failing to connect to PostgreSQL will never fall back to SQLite.
    """
    # 1. Strict production mode - PostgreSQL only, never fall back to SQLite
    if settings.ENVIRONMENT == "production":
        return create_engine(
            settings.DATABASE_URL,
            pool_pre_ping=True,
            pool_size=15,
            max_overflow=25,
        )

    # 2. Testing environment - use SQLite directly for fast, isolated test execution
    if settings.ENVIRONMENT == "testing":
        return create_engine(
            settings.SQLITE_FALLBACK_URL,
            connect_args={"check_same_thread": False},
        )

    # 3. Local development with optional SQLite fallback
    if settings.USE_SQLITE_FALLBACK:
        try:
            # First attempt connecting to PostgreSQL
            engine = create_engine(
                settings.DATABASE_URL,
                pool_pre_ping=True,
                pool_size=10,
                max_overflow=20,
                connect_args={"connect_timeout": 3},
            )
            # Test immediate connectivity
            with engine.connect():
                logger.info("Successfully connected to primary PostgreSQL database.")
                return engine
        except (SQLAlchemyError, OSError, ImportError) as e:
            logger.warning(
                f"PostgreSQL connection unavailable ({e}). Falling back to SQLite: {settings.SQLITE_FALLBACK_URL}"
            )
            return create_engine(
                settings.SQLITE_FALLBACK_URL,
                connect_args={"check_same_thread": False},
            )

    # 3. Default fallback for other environments
    return create_engine(
        settings.DATABASE_URL,
        pool_pre_ping=True,
        pool_size=15,
        max_overflow=25,
    )


def _enable_sqlite_foreign_keys(eng):
    """Enforce SQLite foreign key constraints when not in unit-test fixture mode."""
    if eng.dialect.name == "sqlite" and settings.ENVIRONMENT != "testing":
        @event.listens_for(eng, "connect")
        def _set_sqlite_pragma(dbapi_connection, _connection_record):
            cursor = dbapi_connection.cursor()
            cursor.execute("PRAGMA foreign_keys=ON")
            cursor.close()
    return eng


engine = _enable_sqlite_foreign_keys(get_engine())
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)


def init_db():
    """Initializes tables and applies small idempotent compatibility migrations."""
    Base.metadata.create_all(bind=engine)

    # create_all() does not add columns to an existing table. Keep this additive
    # migration safe for both existing SQLite development DBs and PostgreSQL.
    columns = {column["name"] for column in inspect(engine).get_columns("pipeline_runs")}
    dialect = engine.dialect.name
    if "started_at" not in columns:
        timestamp_type = "TIMESTAMP WITH TIME ZONE" if dialect == "postgresql" else "DATETIME"
        with engine.begin() as connection:
            connection.execute(text(f"ALTER TABLE pipeline_runs ADD COLUMN started_at {timestamp_type}"))
    if "is_seeded" not in columns:
        boolean_default = "FALSE" if dialect == "postgresql" else "0"
        with engine.begin() as connection:
            connection.execute(
                text(
                    f"ALTER TABLE pipeline_runs ADD COLUMN is_seeded BOOLEAN NOT NULL DEFAULT {boolean_default}"
                )
            )
    if "execution_source" not in columns:
        with engine.begin() as connection:
            connection.execute(
                text(
                    "ALTER TABLE pipeline_runs ADD COLUMN execution_source VARCHAR(40) NOT NULL DEFAULT 'unknown'"
                )
            )
    if "is_simulated" not in columns:
        boolean_default = "FALSE" if dialect == "postgresql" else "0"
        with engine.begin() as connection:
            connection.execute(
                text(
                    f"ALTER TABLE pipeline_runs ADD COLUMN is_simulated BOOLEAN NOT NULL DEFAULT {boolean_default}"
                )
            )
    if "is_test_data" not in columns:
        boolean_default = "FALSE" if dialect == "postgresql" else "0"
        with engine.begin() as connection:
            connection.execute(
                text(
                    f"ALTER TABLE pipeline_runs ADD COLUMN is_test_data BOOLEAN NOT NULL DEFAULT {boolean_default}"
                )
            )

    # Identify historical rows inserted by the known bootstrap seeder using parameterized query.
    # Never invent provenance for other existing historical rows (they remain 'unknown').
    with engine.begin() as connection:
        connection.execute(
            text(
                "UPDATE pipeline_runs SET is_seeded = :is_seeded, execution_source = 'seeded' "
                "WHERE workflow_name = 'Autonomous CI Pipeline' "
                "AND repository_id IN (SELECT id FROM repositories "
                "WHERE name = 'AutonomousDevOps/CI-CD-OPTIMIZATION')"
            ),
            {"is_seeded": True},
        )


def get_db_info(session: Session | None = None) -> dict[str, Any]:
    """Returns runtime database dialect, connectivity status, and fallback status."""
    try:
        active_engine = session.get_bind() if session else engine
        driver = active_engine.url.drivername.lower() if active_engine else "sqlite"
    except (SQLAlchemyError, AttributeError, RuntimeError):
        driver = "sqlite"

    is_postgres = "postgresql" in driver
    is_sqlite = "sqlite" in driver
    engine_name = "PostgreSQL" if is_postgres else ("SQLite" if is_sqlite else driver.capitalize())
    fallback_active = is_sqlite and settings.ENVIRONMENT != "testing"
    return {
        "engine_name": engine_name,
        "driver": driver,
        "is_postgres": is_postgres,
        "is_sqlite": is_sqlite,
        "fallback_active": fallback_active,
    }


def get_db() -> Generator[Session, None, None]:
    """FastAPI dependency for yielding transactional database sessions."""
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
