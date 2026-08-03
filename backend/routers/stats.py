"""
Stats & system info router — /api/stats, /api/sync, /api/status
"""
from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from sqlalchemy import func, desc, text
from backend.database import get_db
from backend.models import StockTrade, Politician, DataSync

router = APIRouter(prefix="/api", tags=["stats"])


@router.get("/stats")
def global_stats(db: Session = Depends(get_db)):
    """Aggregate statistics across all data."""
    total_trades = db.query(func.count(StockTrade.id)).scalar()
    total_politicians = db.query(func.count(Politician.id)).scalar()
    total_buys = db.query(func.count(StockTrade.id)).filter(
        StockTrade.transaction_type.ilike("%purchase%")
    ).scalar()
    total_sells = db.query(func.count(StockTrade.id)).filter(
        StockTrade.transaction_type.ilike("%sale%")
    ).scalar()
    late_count = db.query(func.count(StockTrade.id)).filter(
        StockTrade.days_to_disclose > 45
    ).scalar()
    house_count = db.query(func.count(StockTrade.id)).filter(
        StockTrade.chamber == "House"
    ).scalar()
    senate_count = db.query(func.count(StockTrade.id)).filter(
        StockTrade.chamber == "Senate"
    ).scalar()
    total_value_high = db.query(func.sum(StockTrade.amount_high)).scalar() or 0

    last_sync = db.query(DataSync).order_by(desc(DataSync.synced_at)).first()

    return {
        "total_trades": total_trades,
        "total_politicians": total_politicians,
        "total_buys": total_buys,
        "total_sells": total_sells,
        "late_disclosures": late_count,
        "house_trades": house_count,
        "senate_trades": senate_count,
        "total_value_high_estimate": total_value_high,
        "last_sync": str(last_sync.synced_at) if last_sync else None,
    }


@router.get("/status")
def health_check(db: Session = Depends(get_db)):
    """Simple health check endpoint."""
    try:
        db.execute(text("SELECT 1"))
        return {"status": "ok", "db": "connected"}
    except Exception as e:
        return {"status": "error", "detail": str(e)}
