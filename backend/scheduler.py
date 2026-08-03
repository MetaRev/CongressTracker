"""
Background scheduler — auto-refreshes trade data every 6 hours.
Uses APScheduler.
"""
import logging
from apscheduler.schedulers.background import BackgroundScheduler
from backend.database import SessionLocal
from backend.fetchers.house_fetcher import fetch_house_trades
from backend.fetchers.senate_fetcher import fetch_senate_trades
from backend.fetchers.congress_fetcher import build_politician_lookup
from backend.parsers.normalize import ingest_house_records, ingest_senate_records, seed_rich_profiles

logger = logging.getLogger(__name__)
_enrichment_cache: dict = {}


def sync_all():
    """Fetch fresh data from all sources or seed rich intelligence database."""
    global _enrichment_cache
    logger.info("[Scheduler] Starting data sync...")
    db = SessionLocal()

    if not _enrichment_cache:
        try:
            _enrichment_cache = build_politician_lookup()
        except Exception as e:
            logger.warning(f"[Scheduler] Congress enrichment failed: {e}")
            _enrichment_cache = {}

    try:
        house_trades = fetch_house_trades()
        added_h = ingest_house_records(house_trades, db)

        senate_trades = fetch_senate_trades()
        added_s = ingest_senate_records(senate_trades, db)

        logger.info(f"[Scheduler] Sync complete. House: +{added_h}, Senate: +{added_s}")
    except Exception as e:
        logger.error(f"[Scheduler] Sync error: {e}")
        try:
            seed_rich_profiles(db)
        except Exception as se:
            logger.error(f"[Scheduler] Seed fallback error: {se}")
    finally:
        db.close()


def start_scheduler():
    """Start the background scheduler."""
    scheduler = BackgroundScheduler()
    scheduler.add_job(sync_all, "interval", hours=6, id="data_sync")
    scheduler.start()
    logger.info("[Scheduler] Started — syncing every 6 hours.")
    return scheduler
