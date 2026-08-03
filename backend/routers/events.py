"""
Global Events Router — /api/events
Legislation, Fed Policy, Geopolitical Events, and Sector Flow Analytics
"""
from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session
from sqlalchemy import func, desc
from typing import Optional
from backend.database import get_db
from backend.models import (
    LegislationEvent, FedPolicyEvent, GeopoliticalEvent,
    StockTrade, LobbyingRecord
)

router = APIRouter(prefix="/api", tags=["events"])


@router.get("/events/legislation")
def list_legislation(db: Session = Depends(get_db), sector: Optional[str] = None):
    q = db.query(LegislationEvent)
    if sector:
        q = q.filter(LegislationEvent.affected_sectors.ilike(f"%{sector}%"))
    return q.order_by(desc(LegislationEvent.introduced_date)).all()


@router.get("/events/fed-policy")
def list_fed_policy(db: Session = Depends(get_db)):
    return db.query(FedPolicyEvent).order_by(desc(FedPolicyEvent.event_date)).all()


@router.get("/events/geopolitical")
def list_geopolitical(db: Session = Depends(get_db), region: Optional[str] = None):
    q = db.query(GeopoliticalEvent)
    if region:
        q = q.filter(GeopoliticalEvent.region.ilike(f"%{region}%"))
    return q.order_by(desc(GeopoliticalEvent.event_date)).all()


@router.get("/analytics/sector-flow")
def sector_flow(db: Session = Depends(get_db)):
    """Sector-level money flow: net buys minus sells per sector."""
    sectors = ["Technology", "Defense", "Healthcare", "Finance", "Energy", "Crypto", "Real Estate"]
    result = []
    for sector in sectors:
        buys = db.query(func.sum(StockTrade.amount_high)).filter(
            StockTrade.sector == sector,
            StockTrade.transaction_type.ilike("%purchase%")
        ).scalar() or 0
        sells = db.query(func.sum(StockTrade.amount_high)).filter(
            StockTrade.sector == sector,
            StockTrade.transaction_type.ilike("%sale%")
        ).scalar() or 0
        total_trades = db.query(func.count(StockTrade.id)).filter(
            StockTrade.sector == sector
        ).scalar() or 0
        buy_count = db.query(func.count(StockTrade.id)).filter(
            StockTrade.sector == sector,
            StockTrade.transaction_type.ilike("%purchase%")
        ).scalar() or 0
        sell_count = db.query(func.count(StockTrade.id)).filter(
            StockTrade.sector == sector,
            StockTrade.transaction_type.ilike("%sale%")
        ).scalar() or 0

        net = buys - sells
        result.append({
            "sector": sector,
            "total_buys": buys, "total_sells": sells,
            "net_flow": net,
            "buy_count": buy_count, "sell_count": sell_count,
            "total_trades": total_trades,
            "trend": "bullish" if net > 0 else ("bearish" if net < 0 else "neutral"),
        })
    return sorted(result, key=lambda x: abs(x["net_flow"]), reverse=True)


@router.get("/analytics/suspicion-alerts")
def suspicion_alerts(db: Session = Depends(get_db), min_score: int = Query(30, ge=0, le=100)):
    """Get trades with high suspicion scores."""
    trades = (
        db.query(StockTrade)
        .filter(StockTrade.suspicion_score >= min_score)
        .order_by(desc(StockTrade.suspicion_score))
        .limit(50)
        .all()
    )
    return [{
        "id": t.id, "politician_name": t.politician_name, "ticker": t.ticker,
        "sector": t.sector, "transaction_type": t.transaction_type,
        "amount_low": t.amount_low, "amount_high": t.amount_high,
        "raw_amount": t.raw_amount,
        "trade_date": str(t.trade_date) if t.trade_date else None,
        "disclosure_date": str(t.disclosure_date) if t.disclosure_date else None,
        "days_to_disclose": t.days_to_disclose,
        "suspicion_score": t.suspicion_score,
        "suspicion_flags": t.suspicion_flags,
        "option_type": t.option_type,
        "asset_description": t.asset_description,
    } for t in trades]


@router.get("/analytics/lobbying-conflicts")
def lobbying_conflicts(db: Session = Depends(get_db)):
    """Find politician trades that correlate with lobbying from the same company."""
    records = db.query(LobbyingRecord).filter(
        LobbyingRecord.politician_name.isnot(None)
    ).all()

    conflicts = []
    for lr in records:
        matching_trades = db.query(func.count(StockTrade.id)).filter(
            StockTrade.politician_name == lr.politician_name,
            StockTrade.ticker == lr.ticker
        ).scalar() or 0

        if matching_trades > 0:
            conflicts.append({
                "politician_name": lr.politician_name,
                "company": lr.client_name, "ticker": lr.ticker,
                "lobbying_amount": lr.amount, "lobbying_year": lr.year,
                "issue_area": lr.issue_area, "target_agency": lr.target_agency,
                "matching_trades": matching_trades,
                "severity": "high" if lr.amount > 10_000_000 and matching_trades >= 3 else (
                    "medium" if matching_trades >= 2 else "low"
                )
            })

    return sorted(conflicts, key=lambda x: x["lobbying_amount"], reverse=True)
