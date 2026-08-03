"""
FastAPI Application Entry Point
CongTracker — Full Financial Intelligence Platform
"""
import logging
import os
from contextlib import asynccontextmanager
from fastapi import FastAPI, BackgroundTasks
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
from dotenv import load_dotenv

load_dotenv()
logging.basicConfig(level=logging.INFO, format="%(asctime)s [%(levelname)s] %(message)s")
logger = logging.getLogger(__name__)

from backend.database import init_db
from backend.scheduler import sync_all, start_scheduler
from backend.routers import trades, politicians, ceo_insiders, trump_network, events, smart_money, stats


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Startup: init DB, run first sync, start scheduler."""
    logger.info("[App] Initializing database...")
    init_db()

    logger.info("[App] Running initial data sync...")
    sync_all()

    logger.info("[App] Starting background scheduler...")
    scheduler = start_scheduler()
    yield
    logger.info("[App] Shutting down scheduler...")
    scheduler.shutdown()


app = FastAPI(
    title="CongTracker — Financial Intelligence Platform",
    description="Track US Congress trades, CEO insiders, Trump network, hedge funds, sovereign wealth, legislation, Fed policy & geopolitical events.",
    version="2.0.0",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# API routers
app.include_router(trades.router)
app.include_router(politicians.router)
app.include_router(ceo_insiders.router)
app.include_router(trump_network.router)
app.include_router(events.router)
app.include_router(smart_money.router)
app.include_router(stats.router)


@app.post("/api/refresh", tags=["system"])
async def manual_refresh(background_tasks: BackgroundTasks):
    background_tasks.add_task(sync_all)
    return {"message": "Data refresh started in background."}


# Serve frontend static files
PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FRONTEND_DIR = os.path.join(PROJECT_ROOT, "frontend")

if os.path.isdir(FRONTEND_DIR):
    app.mount("/static", StaticFiles(directory=FRONTEND_DIR), name="static")

    @app.get("/", include_in_schema=False)
    async def serve_frontend():
        return FileResponse(os.path.join(FRONTEND_DIR, "index.html"))
