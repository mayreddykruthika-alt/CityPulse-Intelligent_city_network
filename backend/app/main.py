
import asyncio
from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app import config
from app.database.connection import SessionLocal
from app.database.initialize import initialize_database
from app.integration.controller_adapter import ControllerAdapter
from app.services.hub import Hub
from app.services.monitor import Monitor

from app.api import dashboard
from app.api import devices
from app.api import metrics
from app.api import incidents
from app.api import routes
from app.api import live


ALLOWED_ORIGINS = ["http://localhost:5173", "http://127.0.0.1:5173"]


@asynccontextmanager
async def lifespan(app):
    initialize_database()
    task = None
    if config.PT_MONITOR_ENABLED:
        task = asyncio.create_task(app.state.monitor.run())
    yield
    if task:
        task.cancel()


app = FastAPI(
    title="CityPulse API",
    description=(
        "Intelligent City-Wide Network Management "
        "and Self-Healing Communication System"
    ),
    version="1.0.0",
    lifespan=lifespan
)

app.state.allowed_origins = ALLOWED_ORIGINS
app.state.monitor = Monitor(
    ControllerAdapter(config.PT_CONTROLLER_URL, config.PT_CONTROLLER_USERNAME,
                      config.PT_CONTROLLER_PASSWORD),
    SessionLocal, Hub(), config.PT_POLL_SECONDS, config.PT_SETTLE_SECONDS)


# Allow React frontend to communicate with FastAPI
app.add_middleware(
    CORSMiddleware,
    allow_origins=ALLOWED_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"]
)


# Register API routers
app.include_router(
    dashboard.router,
    prefix="/api",
    tags=["Dashboard"]
)

app.include_router(
    devices.router,
    prefix="/api",
    tags=["Devices"]
)

app.include_router(
    metrics.router,
    prefix="/api",
    tags=["Network Metrics"]
)

app.include_router(
    incidents.router,
    prefix="/api",
    tags=["Incidents"]
)

app.include_router(
    routes.router,
    prefix="/api",
    tags=["Routing and Recovery"]
)


app.include_router(
    live.router,
    prefix="/api",
    tags=["Live Network"]
)

app.include_router(live.socket_router)


@app.get("/")
def home():
    return {
        "project": "CityPulse",
        "message": "Welcome to CityPulse Network Management System",
        "status": "Running"
    }


@app.get("/health")
def health():
    return {
        "status": "Healthy",
        "application": "CityPulse"
    }
