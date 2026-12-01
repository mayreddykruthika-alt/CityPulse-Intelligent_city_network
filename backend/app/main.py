
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.database.initialize import initialize_database

from app.api import dashboard
from app.api import devices
from app.api import metrics
from app.api import incidents
from app.api import routes


app = FastAPI(
    title="CityPulse API",
    description=(
        "Intelligent City-Wide Network Management "
        "and Self-Healing Communication System"
    ),
    version="1.0.0"
)


# Allow React frontend to communicate with FastAPI
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5173",
        "http://127.0.0.1:5173"
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"]
)


# Initialize SQLite database when backend starts
@app.on_event("startup")
def startup_event():
    initialize_database()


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
