"""
Smart Money Router — /api/hedge-funds, /api/sovereign-funds
Institutional holdings (13F), Sovereign Wealth Fund allocations
"""
from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session
from sqlalchemy import func, desc
from typing import Optional
from backend.database import get_db
from backend.models import HedgeFund, HedgeFundHolding, SovereignFund, SWFAllocation

router = APIRouter(prefix="/api", tags=["smart_money"])


@router.get("/hedge-funds")
def list_hedge_funds(db: Session = Depends(get_db)):
    funds = db.query(HedgeFund).order_by(desc(HedgeFund.aum)).all()
    result = []
    for f in funds:
        holding_count = db.query(func.count(HedgeFundHolding.id)).filter(
            HedgeFundHolding.fund_id == f.id
        ).scalar() or 0
        result.append({
            "id": f.id, "name": f.name, "manager": f.manager,
            "aum": f.aum, "strategy": f.strategy,
            "hq_location": f.hq_location, "holding_count": holding_count,
        })
    return result


@router.get("/hedge-funds/{fund_id}/holdings")
def fund_holdings(fund_id: int, db: Session = Depends(get_db)):
    fund = db.query(HedgeFund).filter(HedgeFund.id == fund_id).first()
    if not fund:
        return {"error": "Fund not found"}
    holdings = (
        db.query(HedgeFundHolding)
        .filter(HedgeFundHolding.fund_id == fund_id)
        .order_by(desc(HedgeFundHolding.market_value))
        .all()
    )
    return {
        "fund": {"id": fund.id, "name": fund.name, "manager": fund.manager,
                 "aum": fund.aum, "strategy": fund.strategy},
        "holdings": [{
            "ticker": h.ticker, "company_name": h.company_name,
            "shares": h.shares, "market_value": h.market_value,
            "portfolio_pct": h.portfolio_pct,
            "change_type": h.change_type, "change_pct": h.change_pct,
            "quarter": h.quarter, "sector": h.sector,
        } for h in holdings]
    }


@router.get("/hedge-funds/top-holdings")
def top_holdings_across_funds(db: Session = Depends(get_db), limit: int = 20):
    """Most popular stocks across all hedge funds by total value."""
    results = (
        db.query(
            HedgeFundHolding.ticker,
            HedgeFundHolding.company_name,
            func.count(HedgeFundHolding.id).label("fund_count"),
            func.sum(HedgeFundHolding.market_value).label("total_value"),
            func.sum(HedgeFundHolding.shares).label("total_shares"),
        )
        .group_by(HedgeFundHolding.ticker, HedgeFundHolding.company_name)
        .order_by(desc("total_value"))
        .limit(limit)
        .all()
    )
    return [{
        "ticker": r.ticker, "company": r.company_name,
        "fund_count": r.fund_count, "total_value": r.total_value,
        "total_shares": r.total_shares,
    } for r in results]


@router.get("/sovereign-funds")
def list_sovereign_funds(db: Session = Depends(get_db)):
    funds = db.query(SovereignFund).order_by(desc(SovereignFund.aum)).all()
    result = []
    for f in funds:
        alloc_count = db.query(func.count(SWFAllocation.id)).filter(
            SWFAllocation.fund_id == f.id
        ).scalar() or 0
        result.append({
            "id": f.id, "name": f.name, "country": f.country,
            "aum": f.aum, "fund_type": f.fund_type,
            "source_of_wealth": f.source_of_wealth,
            "allocation_count": alloc_count,
        })
    return result


@router.get("/sovereign-funds/{fund_id}/allocations")
def swf_allocations(fund_id: int, db: Session = Depends(get_db)):
    fund = db.query(SovereignFund).filter(SovereignFund.id == fund_id).first()
    if not fund:
        return {"error": "Fund not found"}
    allocs = (
        db.query(SWFAllocation)
        .filter(SWFAllocation.fund_id == fund_id)
        .order_by(desc(SWFAllocation.allocation_pct))
        .all()
    )
    return {
        "fund": {"id": fund.id, "name": fund.name, "country": fund.country,
                 "aum": fund.aum, "fund_type": fund.fund_type},
        "allocations": [{
            "asset_class": a.asset_class, "sector": a.sector, "region": a.region,
            "allocation_pct": a.allocation_pct, "market_value": a.market_value,
            "quarter": a.quarter, "trend": a.trend,
            "notable_holdings": a.notable_holdings,
        } for a in allocs]
    }
