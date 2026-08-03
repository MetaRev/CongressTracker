"""
Trades router — /api/trades
"""
from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session
from sqlalchemy import func, desc
from typing import Optional, List
from datetime import date
from backend.database import get_db
from backend.models import StockTrade
from pydantic import BaseModel

router = APIRouter(prefix="/api/trades", tags=["trades"])


class TradeOut(BaseModel):
    id: int
    politician_name: str
    chamber: str
    ticker: Optional[str]
    asset_description: Optional[str]
    asset_type: Optional[str]
    transaction_type: str
    amount_low: Optional[float]
    amount_high: Optional[float]
    raw_amount: Optional[str]
    trade_date: Optional[date]
    disclosure_date: Optional[date]
    days_to_disclose: Optional[int]
    source_url: Optional[str]

    class Config:
        from_attributes = True


@router.get("", response_model=dict)
def list_trades(
    db: Session = Depends(get_db),
    page: int = Query(1, ge=1),
    per_page: int = Query(50, ge=1, le=200),
    politician: Optional[str] = Query(None),
    ticker: Optional[str] = Query(None),
    chamber: Optional[str] = Query(None),
    transaction_type: Optional[str] = Query(None),
    start_date: Optional[date] = Query(None),
    end_date: Optional[date] = Query(None),
):
    """List all trades with optional filters and pagination."""
    q = db.query(StockTrade)
    if politician:
        q = q.filter(StockTrade.politician_name.ilike(f"%{politician}%"))
    if ticker:
        q = q.filter(StockTrade.ticker.ilike(f"%{ticker}%"))
    if chamber:
        q = q.filter(StockTrade.chamber == chamber)
    if transaction_type:
        q = q.filter(StockTrade.transaction_type.ilike(f"%{transaction_type}%"))
    if start_date:
        q = q.filter(StockTrade.trade_date >= start_date)
    if end_date:
        q = q.filter(StockTrade.trade_date <= end_date)

    total = q.count()
    trades = q.order_by(desc(StockTrade.disclosure_date)).offset((page - 1) * per_page).limit(per_page).all()

    return {
        "total": total,
        "page": page,
        "per_page": per_page,
        "results": [TradeOut.from_orm(t) for t in trades],
    }


@router.get("/recent", response_model=List[TradeOut])
def recent_trades(db: Session = Depends(get_db), limit: int = Query(20, ge=1, le=100)):
    """Get the most recently disclosed trades."""
    trades = (
        db.query(StockTrade)
        .filter(StockTrade.disclosure_date.isnot(None))
        .order_by(desc(StockTrade.disclosure_date))
        .limit(limit)
        .all()
    )
    return [TradeOut.from_orm(t) for t in trades]


@router.get("/top-tickers")
def top_tickers(db: Session = Depends(get_db), limit: int = 15):
    """Most frequently traded tickers among politicians."""
    results = (
        db.query(StockTrade.ticker, func.count(StockTrade.id).label("count"))
        .filter(StockTrade.ticker.isnot(None))
        .group_by(StockTrade.ticker)
        .order_by(desc("count"))
        .limit(limit)
        .all()
    )
    return [{"ticker": r.ticker, "count": r.count} for r in results]


@router.get("/by-type")
def trades_by_type(db: Session = Depends(get_db)):
    """Count of purchases vs sales."""
    results = (
        db.query(StockTrade.transaction_type, func.count(StockTrade.id).label("count"))
        .group_by(StockTrade.transaction_type)
        .all()
    )
    return [{"type": r.transaction_type, "count": r.count} for r in results]


@router.get("/late-disclosures")
def late_disclosures(db: Session = Depends(get_db), threshold_days: int = 45, limit: int = 50):
    """Trades disclosed more than threshold_days after the transaction date."""
    trades = (
        db.query(StockTrade)
        .filter(StockTrade.days_to_disclose > threshold_days)
        .order_by(desc(StockTrade.days_to_disclose))
        .limit(limit)
        .all()
    )
    return [TradeOut.from_orm(t) for t in trades]
