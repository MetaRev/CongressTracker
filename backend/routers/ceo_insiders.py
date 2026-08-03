"""
CEO & Executive Insiders router — /api/ceo-trades, /api/ceo-insiders
SEC Form 4 filings for corporate executives and billionaire CEOs.
"""
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from sqlalchemy import func, desc
from typing import Optional, List
from datetime import date
from backend.database import get_db
from backend.models import CEOInsider, CEOTrade
from pydantic import BaseModel

router = APIRouter(prefix="/api", tags=["ceo_insiders"])


class CEOTradeOut(BaseModel):
    id: int
    ceo_name: str
    company: str
    ticker: str
    transaction_type: str
    shares: float
    price_per_share: float
    total_value: float
    trade_date: date
    filing_date: date
    is_10b5_1: bool
    sec_form_4_url: Optional[str]

    class Config:
        from_attributes = True


class CEOInsiderOut(BaseModel):
    id: int
    name: str
    company: str
    ticker: str
    title: str
    net_worth_estimate: Optional[float]
    trade_count: Optional[int] = 0

    class Config:
        from_attributes = True


@router.get("/ceo-trades", response_model=dict)
def list_ceo_trades(
    db: Session = Depends(get_db),
    page: int = Query(1, ge=1),
    per_page: int = Query(30, ge=1, le=200),
    search: Optional[str] = Query(None),
    ticker: Optional[str] = Query(None),
    transaction_type: Optional[str] = Query(None),
    buys_only: Optional[bool] = Query(False),
):
    """List SEC Form 4 insider trades by corporate CEOs & Executives."""
    q = db.query(CEOTrade)

    if search:
        q = q.filter(
            (CEOTrade.ceo_name.ilike(f"%{search}%")) |
            (CEOTrade.company.ilike(f"%{search}%"))
        )
    if ticker:
        q = q.filter(CEOTrade.ticker.ilike(f"%{ticker}%"))
    if transaction_type:
        q = q.filter(CEOTrade.transaction_type.ilike(f"%{transaction_type}%"))
    if buys_only:
        q = q.filter(CEOTrade.transaction_type == "purchase")

    total = q.count()
    trades = q.order_by(desc(CEOTrade.filing_date)).offset((page - 1) * per_page).limit(per_page).all()

    return {
        "total": total,
        "page": page,
        "per_page": per_page,
        "results": [CEOTradeOut.from_orm(t) for t in trades],
    }


@router.get("/ceo-insiders", response_model=List[CEOInsiderOut])
def list_ceo_insiders(db: Session = Depends(get_db), search: Optional[str] = Query(None)):
    """List all tracked CEOs and executives with trade counts."""
    q = (
        db.query(
            CEOInsider,
            func.count(CEOTrade.id).label("trade_count")
        )
        .outerjoin(CEOTrade, CEOTrade.ceo_id == CEOInsider.id)
        .group_by(CEOInsider.id)
    )
    if search:
        q = q.filter(
            (CEOInsider.name.ilike(f"%{search}%")) |
            (CEOInsider.company.ilike(f"%{search}%")) |
            (CEOInsider.ticker.ilike(f"%{search}%"))
        )

    results = q.order_by(desc(CEOInsider.net_worth_estimate)).all()

    output = []
    for ceo, count in results:
        d = CEOInsiderOut.from_orm(ceo)
        d.trade_count = count
        output.append(d)
    return output


@router.get("/ceo-insiders/{ceo_id}")
def get_ceo_profile(ceo_id: int, db: Session = Depends(get_db)):
    """Get full profile and Form 4 history for a CEO."""
    ceo = db.query(CEOInsider).filter(CEOInsider.id == ceo_id).first()
    if not ceo:
        raise HTTPException(status_code=404, detail="CEO not found")

    trades = db.query(CEOTrade).filter(CEOTrade.ceo_id == ceo_id).order_by(desc(CEOTrade.trade_date)).all()
    buys = [t for t in trades if t.transaction_type == "purchase"]
    sells = [t for t in trades if t.transaction_type == "sale"]

    total_buy_val = sum(t.total_value for t in buys)
    total_sell_val = sum(t.total_value for t in sells)

    return {
        "ceo": CEOInsiderOut.from_orm(ceo),
        "total_trades": len(trades),
        "total_buys": len(buys),
        "total_sells": len(sells),
        "total_buy_volume": total_buy_val,
        "total_sell_volume": total_sell_val,
        "trades": [CEOTradeOut.from_orm(t) for t in trades],
    }


@router.get("/ceo-trades/top-buys")
def top_ceo_buys(db: Session = Depends(get_db), limit: int = 15):
    """Biggest direct open-market purchases by CEOs (strong conviction buys)."""
    trades = (
        db.query(CEOTrade)
        .filter(CEOTrade.transaction_type == "purchase")
        .order_by(desc(CEOTrade.total_value))
        .limit(limit)
        .all()
    )
    return [CEOTradeOut.from_orm(t) for t in trades]
