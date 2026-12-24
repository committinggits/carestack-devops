import logging
import os
import time
import uuid
from contextlib import asynccontextmanager
from datetime import datetime, timezone
from typing import Literal

from fastapi import Depends, FastAPI, HTTPException, Request, status
from fastapi.responses import JSONResponse, Response
from prometheus_client import CONTENT_TYPE_LATEST, Counter, Histogram, generate_latest
from pydantic import BaseModel, Field
from sqlalchemy import DateTime, String, Text, create_engine, select, text
from sqlalchemy.orm import DeclarativeBase, Mapped, Session, mapped_column, sessionmaker

# ---------------------------------------------------------------------------
# Logging & Configuration
# ---------------------------------------------------------------------------
logging.basicConfig(
    level=os.getenv("LOG_LEVEL", "INFO"),
    format="%(asctime)s level=%(levelname)s logger=%(name)s msg=%(message)s",
)
logger = logging.getLogger("carestack.api")

APP_VERSION = os.getenv("APP_VERSION", "1.0.0")
DATABASE_URL = os.getenv("DATABASE_URL", "sqlite:///./carestack_local.db")

connect_args = {"check_same_thread": False} if DATABASE_URL.startswith("sqlite") else {}
engine = create_engine(DATABASE_URL, pool_pre_ping=True, connect_args=connect_args)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)


# ---------------------------------------------------------------------------
# Database Model (Synthetic virtual clinic intake data only — NO real PHI)
# ---------------------------------------------------------------------------
class Base(DeclarativeBase):
    pass


class IntakeRecord(Base):
    __tablename__ = "intake_records"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, index=True)
    patient_alias: Mapped[str] = mapped_column(String(100), nullable=False)
    pain_region: Mapped[str] = mapped_column(String(50), nullable=False)
    severity: Mapped[str] = mapped_column(String(20), nullable=False)
    notes: Mapped[str] = mapped_column(Text, default="", nullable=False)
    status: Mapped[str] = mapped_column(String(30), default="received", nullable=False)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc),
        nullable=False,
    )


def init_db() -> None:
    Base.metadata.create_all(bind=engine)


def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


# ---------------------------------------------------------------------------
# Prometheus Metrics
# ---------------------------------------------------------------------------
HTTP_REQUESTS_TOTAL = Counter(
    "carestack_http_requests_total",
    "Total HTTP requests handled by CareStack API",
    ["method", "endpoint", "status"],
)
HTTP_REQUEST_DURATION = Histogram(
    "carestack_http_request_duration_seconds",
    "HTTP request latency in seconds",
    ["method", "endpoint"],
)
INTAKE_SUBMISSIONS_TOTAL = Counter(
    "carestack_intake_submissions_total",
    "Total synthetic patient intake submissions by severity",
    ["severity", "pain_region"],
)


# ---------------------------------------------------------------------------
# Schemas
# ---------------------------------------------------------------------------
class IntakeCreate(BaseModel):
    patient_alias: str = Field(..., min_length=2, max_length=100, examples=["demo-patient-01"])
    pain_region: Literal["neck", "back", "shoulder", "knee", "hip", "other"]
    severity: Literal["low", "moderate", "high"]
    notes: str = Field(default="", max_length=500)


class IntakeResponse(BaseModel):
    id: str
    patient_alias: str
    pain_region: str
    severity: str
    notes: str
    status: str
    created_at: datetime

    model_config = {"from_attributes": True}


# ---------------------------------------------------------------------------
# Application Lifecycle
# ---------------------------------------------------------------------------
@asynccontextmanager
async def lifespan(_: FastAPI):
    logger.info("starting carestack api version=%s", APP_VERSION)
    try:
        init_db()
        logger.info("database initialized")
    except Exception as exc:
        logger.warning("database init deferred: %s", exc)
    yield
    logger.info("shutting down carestack api")


app = FastAPI(
    title="CareStack Intake API",
    description="Synthetic virtual clinic musculoskeletal intake service for DevOps portfolio demo.",
    version=APP_VERSION,
    lifespan=lifespan,
)


@app.middleware("http")
async def metrics_middleware(request: Request, call_next):
    start = time.perf_counter()
    response = await call_next(request)
    duration = time.perf_counter() - start
    endpoint = request.url.path
    if endpoint != "/metrics":
        HTTP_REQUESTS_TOTAL.labels(
            method=request.method,
            endpoint=endpoint,
            status=str(response.status_code),
        ).inc()
        HTTP_REQUEST_DURATION.labels(method=request.method, endpoint=endpoint).observe(duration)
    return response


# ---------------------------------------------------------------------------
# Operational Endpoints
# ---------------------------------------------------------------------------
@app.get("/healthz", tags=["ops"])
def healthz():
    """Liveness probe endpoint."""
    return {"status": "ok", "version": APP_VERSION}


@app.get("/readyz", tags=["ops"])
def readyz(db: Session = Depends(get_db)):
    """Readiness probe verifying database connectivity."""
    try:
        db.execute(text("SELECT 1"))
        return {"status": "ready", "database": "ok"}
    except Exception as exc:
        logger.error("readiness check failed: %s", exc)
        return JSONResponse(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            content={"status": "not_ready", "database": "error"},
        )


@app.get("/metrics", tags=["ops"])
def metrics():
    """Prometheus scrape endpoint."""
    return Response(content=generate_latest(), media_type=CONTENT_TYPE_LATEST)


# ---------------------------------------------------------------------------
# Domain Endpoints (Synthetic Intake Workflow)
# ---------------------------------------------------------------------------
@app.post("/api/v1/intake", response_model=IntakeResponse, status_code=status.HTTP_201_CREATED, tags=["intake"])
def create_intake(payload: IntakeCreate, db: Session = Depends(get_db)):
    record = IntakeRecord(
        id=str(uuid.uuid4()),
        patient_alias=payload.patient_alias,
        pain_region=payload.pain_region,
        severity=payload.severity,
        notes=payload.notes,
        status="received",
    )
    db.add(record)
    db.commit()
    db.refresh(record)
    INTAKE_SUBMISSIONS_TOTAL.labels(
        severity=record.severity,
        pain_region=record.pain_region,
    ).inc()
    logger.info("created intake id=%s region=%s severity=%s", record.id, record.pain_region, record.severity)
    return record


@app.get("/api/v1/intake/{intake_id}", response_model=IntakeResponse, tags=["intake"])
def get_intake(intake_id: str, db: Session = Depends(get_db)):
    record = db.get(IntakeRecord, intake_id)
    if not record:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Intake record not found")
    return record


@app.get("/api/v1/intakes", response_model=list[IntakeResponse], tags=["intake"])
def list_intakes(limit: int = 20, db: Session = Depends(get_db)):
    safe_limit = max(1, min(limit, 100))
    stmt = select(IntakeRecord).order_by(IntakeRecord.created_at.desc()).limit(safe_limit)
    return list(db.scalars(stmt).all())
