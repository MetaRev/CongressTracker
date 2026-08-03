"""
Politicians router — /api/politicians
Provides detailed profile data including Net Worth, Asset Inventory (Real Estate, Crypto, Currencies),
Disclosed Income Sources, and Historical Trade Timelines.
"""
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from sqlalchemy import func, desc
from typing import Optional, List
from backend.database import get_db
from backend.models import Politician, StockTrade, AssetHolding, IncomeSource
from pydantic import BaseModel

router = APIRouter(prefix="/api/politicians", tags=["politicians"])


class PoliticianOut(BaseModel):
    id: int
    name: str
    first_name: Optional[str]
    last_name: Optional[str]
    party: Optional[str]
    chamber: Optional[str]
    state: Optional[str]
    photo_url: Optional[str]
    bio_url: Optional[str]
    net_worth_low: Optional[float] = None
    net_worth_high: Optional[float] = None
    net_worth_year: Optional[int] = None
    trade_count: Optional[int] = 0

    class Config:
        from_attributes = True


@router.get("", response_model=List[PoliticianOut])
def list_politicians(
    db: Session = Depends(get_db),
    chamber: Optional[str] = Query(None),
    party: Optional[str] = Query(None),
    search: Optional[str] = Query(None),
):
    q = (
        db.query(
            Politician,
            func.count(StockTrade.id).label("trade_count")
        )
        .outerjoin(StockTrade, StockTrade.politician_id == Politician.id)
        .group_by(Politician.id)
    )
    if chamber:
        q = q.filter(Politician.chamber == chamber)
    if party:
        q = q.filter(Politician.party == party)
    if search:
        q = q.filter(Politician.name.ilike(f"%{search}%"))

    results = q.order_by(desc("trade_count")).all()

    output = []
    for pol, count in results:
        d = PoliticianOut.from_orm(pol)
        d.trade_count = count
        output.append(d)
    return output


@router.get("/leaderboard")
def leaderboard(db: Session = Depends(get_db), limit: int = 25):
    results = (
        db.query(
            Politician,
            func.count(StockTrade.id).label("trade_count"),
            func.sum(StockTrade.amount_high).label("total_value"),
        )
        .outerjoin(StockTrade, StockTrade.politician_id == Politician.id)
        .group_by(Politician.id)
        .order_by(desc("trade_count"))
        .limit(limit)
        .all()
    )
    return [
        {
            "id": pol.id,
            "name": pol.name,
            "party": pol.party,
            "chamber": pol.chamber,
            "state": pol.state,
            "photo_url": pol.photo_url,
            "net_worth_low": pol.net_worth_low,
            "net_worth_high": pol.net_worth_high,
            "trade_count": count or 0,
            "total_value_max": total or 0,
        }
        for pol, count, total in results
    ]


@router.get("/{politician_id}")
def get_politician_profile(politician_id: int, db: Session = Depends(get_db)):
    """Fetch complete profile including Net Worth, Assets (Real Estate, Crypto, Currencies), Incomes, and Trades."""
    pol = db.query(Politician).filter(Politician.id == politician_id).first()
    if not pol:
        raise HTTPException(status_code=404, detail="Politician not found")

    count = db.query(func.count(StockTrade.id)).filter(StockTrade.politician_id == politician_id).scalar()

    # Assets & Properties
    assets = db.query(AssetHolding).filter(AssetHolding.politician_id == politician_id).all()
    # Income Sources
    incomes = db.query(IncomeSource).filter(IncomeSource.politician_id == politician_id).all()

    # Asset Categories breakdown
    categories = {}
    for a in assets:
        cat = a.asset_category or "Other"
        categories[cat] = categories.get(cat, 0) + 1

    return {
        "politician": PoliticianOut.from_orm(pol),
        "trade_count": count,
        "assets": [
            {
                "id": a.id,
                "asset_name": a.asset_name,
                "asset_category": a.asset_category,
                "value_low": a.value_low,
                "value_high": a.value_high,
                "location": a.location,
                "year": a.year,
            }
            for a in assets
        ],
        "incomes": [
            {
                "id": i.id,
                "source_name": i.source_name,
                "income_type": i.income_type,
                "amount_low": i.amount_low,
                "amount_high": i.amount_high,
                "year": i.year,
            }
            for i in incomes
        ],
        "asset_categories": categories,
    }


@router.get("/{politician_id}/trades")
def politician_trades(
    politician_id: int,
    db: Session = Depends(get_db),
    limit: int = Query(200, le=1000),
    year: Optional[int] = Query(None),
):
    """Fetch trade history with support for historical records (2018-2026)."""
    pol = db.query(Politician).filter(Politician.id == politician_id).first()
    if not pol:
        raise HTTPException(status_code=404, detail="Politician not found")

    q = db.query(StockTrade).filter(StockTrade.politician_id == politician_id)
    if year:
        q = q.filter(func.strftime('%Y', StockTrade.trade_date) == str(year))

    trades = q.order_by(desc(StockTrade.trade_date)).limit(limit).all()

    return {
        "politician": PoliticianOut.from_orm(pol),
        "total": len(trades),
        "trades": [
            {
                "id": t.id,
                "ticker": t.ticker,
                "asset_description": t.asset_description,
                "asset_type": t.asset_type,
                "asset_category": t.asset_category or "Equities",
                "transaction_type": t.transaction_type,
                "amount_low": t.amount_low,
                "amount_high": t.amount_high,
                "raw_amount": t.raw_amount,
                "trade_date": str(t.trade_date) if t.trade_date else None,
                "disclosure_date": str(t.disclosure_date) if t.disclosure_date else None,
                "days_to_disclose": t.days_to_disclose,
                "source_url": t.source_url,
            }
            for t in trades
        ],
    }


@router.get("/{politician_id}/stats")
def politician_stats(politician_id: int, db: Session = Depends(get_db)):
    pol = db.query(Politician).filter(Politician.id == politician_id).first()
    if not pol:
        raise HTTPException(status_code=404, detail="Politician not found")

    trades = db.query(StockTrade).filter(StockTrade.politician_id == politician_id).all()
    buys = [t for t in trades if "purchase" in (t.transaction_type or "").lower()]
    sells = [t for t in trades if "sale" in (t.transaction_type or "").lower()]

    top_tickers = {}
    for t in trades:
        if t.ticker:
            top_tickers[t.ticker] = top_tickers.get(t.ticker, 0) + 1
    top_tickers = sorted(top_tickers.items(), key=lambda x: x[1], reverse=True)[:5]

    total_low = sum(t.amount_low or 0 for t in trades)
    total_high = sum(t.amount_high or 0 for t in trades)
    late = [t for t in trades if t.days_to_disclose and t.days_to_disclose > 45]

    return {
        "total_trades": len(trades),
        "buys": len(buys),
        "sells": len(sells),
        "late_disclosures": len(late),
        "total_value_low": total_low,
        "total_value_high": total_high,
        "net_worth_low": pol.net_worth_low,
        "net_worth_high": pol.net_worth_high,
        "top_tickers": [{"ticker": t, "count": c} for t, c in top_tickers],
    }
