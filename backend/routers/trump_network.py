"""
Trump Inner Circle & Network Router — /api/trump-trades, /api/trump-network
Tracks financial transactions, DJT equity, Crypto projects, Real Estate acquisitions,
and DOGE efficiency investments across Trump's family, government advisors, and CEO allies.
"""
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from sqlalchemy import func, desc
from typing import Optional, List
from datetime import date
from backend.database import get_db
from backend.models import TrumpMember, TrumpTrade
from pydantic import BaseModel

router = APIRouter(prefix="/api", tags=["trump_network"])


class TrumpTradeOut(BaseModel):
    id: int
    member_name: str
    role_category: str
    asset_name: str
    ticker: Optional[str]
    asset_category: str
    transaction_type: str
    amount_low: Optional[float]
    amount_high: Optional[float]
    raw_amount: Optional[str]
    trade_date: date
    disclosure_date: date
    details: Optional[str]

    class Config:
        from_attributes = True


class TrumpMemberOut(BaseModel):
    id: int
    name: str
    role_category: str
    title: str
    net_worth_estimate: Optional[float]
    primary_entity: Optional[str]
    key_assets_summary: Optional[str]
    trade_count: Optional[int] = 0

    class Config:
        from_attributes = True


@router.get("/trump-trades", response_model=dict)
def list_trump_trades(
    db: Session = Depends(get_db),
    page: int = Query(1, ge=1),
    per_page: int = Query(30, ge=1, le=200),
    role_category: Optional[str] = Query(None),
    search: Optional[str] = Query(None),
):
    """List financial disclosures for Trump, family, DOGE team & CEO allies."""
    q = db.query(TrumpTrade)

    if role_category:
        q = q.filter(TrumpTrade.role_category.ilike(f"%{role_category}%"))
    if search:
        q = q.filter(
            (TrumpTrade.member_name.ilike(f"%{search}%")) |
            (TrumpTrade.asset_name.ilike(f"%{search}%")) |
            (TrumpTrade.ticker.ilike(f"%{search}%"))
        )

    total = q.count()
    trades = q.order_by(desc(TrumpTrade.trade_date)).offset((page - 1) * per_page).limit(per_page).all()

    return {
        "total": total,
        "page": page,
        "per_page": per_page,
        "results": [TrumpTradeOut.from_orm(t) for t in trades],
    }


@router.get("/trump-network", response_model=List[TrumpMemberOut])
def list_trump_network(
    db: Session = Depends(get_db),
    role_category: Optional[str] = Query(None)
):
    """List Trump Network members (Family, DOGE/Gov, CEO Allies) with deal counts."""
    q = (
        db.query(
            TrumpMember,
            func.count(TrumpTrade.id).label("trade_count")
        )
        .outerjoin(TrumpTrade, TrumpTrade.member_id == TrumpMember.id)
        .group_by(TrumpMember.id)
    )
    if role_category:
        q = q.filter(TrumpMember.role_category.ilike(f"%{role_category}%"))

    results = q.order_by(desc(TrumpMember.net_worth_estimate)).all()

    output = []
    for m, count in results:
        d = TrumpMemberOut.from_orm(m)
        d.trade_count = count
        output.append(d)
    return output
