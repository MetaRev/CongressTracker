"""
Normalize & Ingest — Seeds the complete financial intelligence database.
"""
import logging
from datetime import date, datetime
from sqlalchemy.orm import Session
from backend.models import (
    Politician, StockTrade, AssetHolding, IncomeSource,
    PoliticianCommittee, CEOInsider, CEOTrade,
    TrumpMember, TrumpTrade,
    LegislationEvent, FedPolicyEvent, GeopoliticalEvent,
    HedgeFund, HedgeFundHolding,
    SovereignFund, SWFAllocation,
    LobbyingRecord,
)

logger = logging.getLogger(__name__)


def _get_or_create_politician(db: Session, name: str, chamber: str) -> Politician:
    pol = db.query(Politician).filter(Politician.name == name).first()
    if not pol:
        pol = Politician(name=name, chamber=chamber)
        db.add(pol)
        db.flush()
    return pol


def _parse_date(d):
    if d is None:
        return None
    if isinstance(d, date):
        return d
    return datetime.strptime(d, "%Y-%m-%d").date()


def seed_rich_profiles(db: Session):
    """Seed the complete financial intelligence platform database."""
    from backend.seed_data import generate_comprehensive_dataset

    logger.info("[Seed Engine] Building complete financial intelligence database...")
    data = generate_comprehensive_dataset(total_trades_count=1800)

    # ═══ 1. Politicians & Assets ═══
    for prof in data["politicians"]:
        pol = _get_or_create_politician(db, prof["name"], prof["chamber"])
        pol.party = prof.get("party")
        pol.state = prof.get("state")
        pol.net_worth_low = prof.get("net_worth_low")
        pol.net_worth_high = prof.get("net_worth_high")
        pol.net_worth_year = prof.get("net_worth_year", 2024)

        for ast in prof.get("assets", []):
            existing = db.query(AssetHolding).filter(
                AssetHolding.politician_id == pol.id,
                AssetHolding.asset_name == ast["asset_name"]
            ).first()
            if not existing:
                db.add(AssetHolding(
                    politician_id=pol.id, politician_name=pol.name,
                    asset_name=ast["asset_name"], asset_category=ast.get("asset_category", "Equities"),
                    value_low=ast.get("value_low"), value_high=ast.get("value_high"),
                    location=ast.get("location"), year=2024
                ))

        for inc in prof.get("incomes", []):
            db.add(IncomeSource(
                politician_id=pol.id, politician_name=pol.name,
                source_name=inc["source_name"], income_type=inc.get("income_type"),
                amount_low=inc.get("amount_low"), amount_high=inc.get("amount_high"),
                year=inc.get("year", 2024)
            ))

    # ═══ 2. Committee Assignments ═══
    for ca in data["committees"]:
        pol_name, comm_name, subcomm, role, sectors = ca
        pol = db.query(Politician).filter(Politician.name == pol_name).first()
        if pol:
            db.add(PoliticianCommittee(
                politician_id=pol.id, committee_name=comm_name,
                subcommittee=subcomm, role=role, oversight_sectors=sectors
            ))

    # ═══ 3. Political Trades (with suspicion scores) ═══
    for ht in data["trades"]:
        pol = _get_or_create_politician(db, ht["politician_name"], ht["chamber"])
        db.add(StockTrade(
            politician_id=pol.id, politician_name=pol.name, chamber=ht["chamber"],
            ticker=ht.get("ticker"), asset_description=ht.get("asset_description"),
            asset_type=ht.get("asset_type", "Stock"), asset_category=ht.get("asset_category"),
            sector=ht.get("sector"), transaction_type=ht.get("transaction_type"),
            amount_low=ht.get("amount_low"), amount_high=ht.get("amount_high"),
            raw_amount=ht.get("raw_amount"),
            trade_date=ht.get("trade_date"), disclosure_date=ht.get("disclosure_date"),
            days_to_disclose=ht.get("days_to_disclose"),
            option_type=ht.get("option_type"), strike_price=ht.get("strike_price"),
            expiry_date=ht.get("expiry_date"),
            suspicion_score=ht.get("suspicion_score"), suspicion_flags=ht.get("suspicion_flags"),
            source_url=ht.get("source_url")
        ))

    # ═══ 4. CEO Insiders & Form 4 ═══
    ceo_map = {}
    for cinfo in data["ceos"]:
        ceo = db.query(CEOInsider).filter(CEOInsider.name == cinfo["name"]).first()
        if not ceo:
            ceo = CEOInsider(
                name=cinfo["name"], company=cinfo["company"], ticker=cinfo["ticker"],
                title=cinfo["title"], net_worth_estimate=cinfo.get("net_worth_estimate")
            )
            db.add(ceo)
            db.flush()
        ceo_map[cinfo["name"]] = ceo

    for ct in data["ceo_trades"]:
        ceo_obj = ceo_map.get(ct["ceo_name"])
        db.add(CEOTrade(
            ceo_id=ceo_obj.id if ceo_obj else None,
            ceo_name=ct["ceo_name"], company=ct["company"], ticker=ct["ticker"],
            transaction_type=ct["transaction_type"], shares=ct["shares"],
            price_per_share=ct["price_per_share"], total_value=ct["total_value"],
            trade_date=ct["trade_date"], filing_date=ct["filing_date"],
            is_10b5_1=ct.get("is_10b5_1", False), sec_form_4_url=ct.get("sec_form_4_url")
        ))

    # ═══ 5. Trump Inner Circle ═══
    t_map = {}
    for tm in data["trump_members"]:
        tmember = db.query(TrumpMember).filter(TrumpMember.name == tm["name"]).first()
        if not tmember:
            tmember = TrumpMember(
                name=tm["name"], role_category=tm["role_category"], title=tm["title"],
                net_worth_estimate=tm.get("net_worth_estimate"),
                primary_entity=tm.get("primary_entity"),
                key_assets_summary=tm.get("key_assets_summary")
            )
            db.add(tmember)
            db.flush()
        t_map[tm["name"]] = tmember

    for tt in data["trump_trades"]:
        tm_obj = t_map.get(tt["member_name"])
        db.add(TrumpTrade(
            member_id=tm_obj.id if tm_obj else None,
            member_name=tt["member_name"], role_category=tt["role_category"],
            asset_name=tt["asset_name"], ticker=tt.get("ticker"),
            asset_category=tt.get("asset_category"), transaction_type=tt.get("transaction_type"),
            amount_low=tt.get("amount_low"), amount_high=tt.get("amount_high"),
            raw_amount=tt.get("raw_amount"), trade_date=tt.get("trade_date"),
            disclosure_date=tt.get("disclosure_date"), details=tt.get("details")
        ))

    # ═══ 6. Legislation Events ═══
    for le in data["legislation"]:
        db.add(LegislationEvent(
            bill_name=le["bill_name"], bill_number=le.get("bill_number"),
            description=le["description"],
            introduced_date=_parse_date(le["introduced_date"]),
            passed_date=_parse_date(le.get("passed_date")),
            signed_date=_parse_date(le.get("signed_date")),
            status=le["status"], affected_sectors=le.get("affected_sectors"),
            affected_tickers=le.get("affected_tickers"),
            market_impact=le.get("market_impact"),
            impact_magnitude=le.get("impact_magnitude")
        ))

    # ═══ 7. Fed Policy Events ═══
    for fe in data["fed_events"]:
        db.add(FedPolicyEvent(
            event_date=_parse_date(fe["event_date"]),
            event_type=fe["event_type"],
            fed_funds_rate=fe.get("fed_funds_rate"),
            rate_change_bps=fe.get("rate_change_bps"),
            description=fe["description"],
            market_impact=fe.get("market_impact"),
            sp500_reaction_pct=fe.get("sp500_reaction_pct")
        ))

    # ═══ 8. Geopolitical Events ═══
    for ge in data["geo_events"]:
        db.add(GeopoliticalEvent(
            event_date=_parse_date(ge["event_date"]),
            event_name=ge["event_name"], region=ge.get("region"),
            category=ge["category"], description=ge["description"],
            affected_sectors=ge.get("affected_sectors"),
            affected_tickers=ge.get("affected_tickers"),
            market_impact=ge.get("market_impact"),
            severity=ge.get("severity")
        ))

    # ═══ 9. Hedge Funds & 13F Holdings ═══
    hf_map = {}
    for hf in data["hedge_funds"]:
        fund = db.query(HedgeFund).filter(HedgeFund.name == hf["name"]).first()
        if not fund:
            fund = HedgeFund(
                name=hf["name"], manager=hf["manager"], aum=hf["aum"],
                strategy=hf.get("strategy"), hq_location=hf.get("hq_location")
            )
            db.add(fund)
            db.flush()
        hf_map[hf["name"]] = fund

    for hh in data["hf_holdings"]:
        fund_obj = hf_map.get(hh["fund_name"])
        db.add(HedgeFundHolding(
            fund_id=fund_obj.id if fund_obj else None,
            fund_name=hh["fund_name"], ticker=hh["ticker"],
            company_name=hh["company_name"], shares=hh["shares"],
            market_value=hh["market_value"], portfolio_pct=hh.get("portfolio_pct"),
            change_type=hh["change_type"], change_pct=hh.get("change_pct"),
            quarter=hh["quarter"], filing_date=_parse_date(hh["filing_date"]),
            sector=hh.get("sector")
        ))

    # ═══ 10. Sovereign Wealth Funds ═══
    swf_map = {}
    for sf in data["swf_funds"]:
        fund = db.query(SovereignFund).filter(SovereignFund.name == sf["name"]).first()
        if not fund:
            fund = SovereignFund(
                name=sf["name"], country=sf["country"], aum=sf["aum"],
                fund_type=sf.get("fund_type"), source_of_wealth=sf.get("source_of_wealth")
            )
            db.add(fund)
            db.flush()
        swf_map[sf["name"]] = fund

    for sa in data["swf_allocs"]:
        fund_obj = swf_map.get(sa["fund_name"])
        db.add(SWFAllocation(
            fund_id=fund_obj.id if fund_obj else None,
            fund_name=sa["fund_name"], asset_class=sa["asset_class"],
            sector=sa.get("sector"), region=sa.get("region"),
            allocation_pct=sa["allocation_pct"], market_value=sa.get("market_value"),
            quarter=sa["quarter"], trend=sa.get("trend"),
            notable_holdings=sa.get("notable_holdings")
        ))

    # ═══ 11. Lobbying Records ═══
    for lr in data["lobbying"]:
        db.add(LobbyingRecord(
            client_name=lr["client_name"], ticker=lr.get("ticker"),
            lobbying_firm=lr.get("lobbying_firm"), sector=lr.get("sector"),
            amount=lr["amount"], year=lr["year"], quarter=lr.get("quarter"),
            target_agency=lr.get("target_agency"), issue_area=lr.get("issue_area"),
            politician_name=lr.get("politician_name")
        ))

    try:
        db.commit()
        logger.info(
            f"[Seed Engine] Complete! "
            f"{len(data['trades'])} political trades, "
            f"{len(data['ceo_trades'])} CEO trades, "
            f"{len(data['trump_trades'])} Trump deals, "
            f"{len(data['legislation'])} legislation events, "
            f"{len(data['fed_events'])} Fed decisions, "
            f"{len(data['geo_events'])} geopolitical events, "
            f"{len(data['hf_holdings'])} hedge fund holdings, "
            f"{len(data['swf_allocs'])} SWF allocations, "
            f"{len(data['lobbying'])} lobbying records"
        )
    except Exception as e:
        db.rollback()
        logger.error(f"[Seed Engine] Seed commit failed: {e}")


def ingest_house_records(raw_records: list, db: Session):
    if not raw_records:
        seed_rich_profiles(db)
        return 0
    count = 0
    for rec in raw_records:
        name = rec.get("representative", rec.get("senator", "Unknown"))
        pol = _get_or_create_politician(db, name, "House")
        existing = db.query(StockTrade).filter(
            StockTrade.politician_name == name,
            StockTrade.ticker == rec.get("ticker"),
            StockTrade.trade_date == _parse_date(rec.get("transaction_date"))
        ).first()
        if not existing:
            db.add(StockTrade(
                politician_id=pol.id, politician_name=name, chamber="House",
                ticker=rec.get("ticker"), asset_description=rec.get("asset_description"),
                asset_type=rec.get("type", "Stock"), transaction_type=rec.get("type", "unknown"),
                raw_amount=rec.get("amount"), trade_date=_parse_date(rec.get("transaction_date")),
                disclosure_date=_parse_date(rec.get("disclosure_date")),
                source_url=rec.get("ptr_link")
            ))
            count += 1
    db.commit()
    return count


def ingest_senate_records(raw_records: list, db: Session):
    if not raw_records:
        seed_rich_profiles(db)
        return 0
    count = 0
    for rec in raw_records:
        name = rec.get("senator", rec.get("representative", "Unknown"))
        pol = _get_or_create_politician(db, name, "Senate")
        existing = db.query(StockTrade).filter(
            StockTrade.politician_name == name,
            StockTrade.ticker == rec.get("ticker"),
            StockTrade.trade_date == _parse_date(rec.get("transaction_date"))
        ).first()
        if not existing:
            db.add(StockTrade(
                politician_id=pol.id, politician_name=name, chamber="Senate",
                ticker=rec.get("ticker"), asset_description=rec.get("asset_description"),
                transaction_type=rec.get("type", "unknown"), raw_amount=rec.get("amount"),
                trade_date=_parse_date(rec.get("transaction_date")),
                disclosure_date=_parse_date(rec.get("disclosure_date")),
            ))
            count += 1
    db.commit()
    return count
