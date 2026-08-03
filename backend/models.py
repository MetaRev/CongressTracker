"""
SQLAlchemy ORM Models — Full Financial Intelligence Platform
Covers: STOCK Act Trades, CEO Insiders, Trump Network, Committee Assignments,
Suspicion Alerts, Legislation, Fed Policy, Geopolitical Events, Hedge Funds,
Sovereign Wealth Funds, Lobbying Records
"""
from sqlalchemy import Column, Integer, String, Float, Date, DateTime, ForeignKey, Text, Boolean
from sqlalchemy.orm import relationship
from datetime import datetime
from backend.database import Base


# ═══════════════════════════════════════════════════════
#  POLITICAL TRACKING
# ═══════════════════════════════════════════════════════

class Politician(Base):
    __tablename__ = "politicians"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, index=True)
    first_name = Column(String, nullable=True)
    last_name = Column(String, nullable=True)
    party = Column(String, nullable=True)
    chamber = Column(String, nullable=True)
    state = Column(String, nullable=True)
    district = Column(String, nullable=True)
    bio_url = Column(String, nullable=True)
    photo_url = Column(String, nullable=True)

    net_worth_low = Column(Float, nullable=True)
    net_worth_high = Column(Float, nullable=True)
    net_worth_year = Column(Integer, nullable=True)

    trades = relationship("StockTrade", back_populates="politician")
    assets = relationship("AssetHolding", back_populates="politician")
    incomes = relationship("IncomeSource", back_populates="politician")
    committees = relationship("PoliticianCommittee", back_populates="politician")


class StockTrade(Base):
    __tablename__ = "stock_trades"

    id = Column(Integer, primary_key=True, index=True)
    politician_id = Column(Integer, ForeignKey("politicians.id"), nullable=True)
    politician_name = Column(String, index=True)
    chamber = Column(String)
    ticker = Column(String, index=True, nullable=True)
    asset_description = Column(Text, nullable=True)
    asset_type = Column(String, nullable=True)          # Stock, Call Option, Put Option
    asset_category = Column(String, nullable=True)
    sector = Column(String, nullable=True)               # Technology, Healthcare, Defense, Energy, Finance
    transaction_type = Column(String)
    amount_low = Column(Float, nullable=True)
    amount_high = Column(Float, nullable=True)
    trade_date = Column(Date, nullable=True)
    disclosure_date = Column(Date, nullable=True)
    days_to_disclose = Column(Integer, nullable=True)
    source_url = Column(String, nullable=True)
    raw_amount = Column(String, nullable=True)
    # Options fields
    option_type = Column(String, nullable=True)          # call, put, None for stocks
    strike_price = Column(Float, nullable=True)
    expiry_date = Column(Date, nullable=True)
    # Intelligence fields
    suspicion_score = Column(Integer, nullable=True)     # 0-100
    suspicion_flags = Column(Text, nullable=True)        # JSON array of flag reasons
    created_at = Column(DateTime, default=datetime.utcnow)

    politician = relationship("Politician", back_populates="trades")


class PoliticianCommittee(Base):
    __tablename__ = "politician_committees"

    id = Column(Integer, primary_key=True, index=True)
    politician_id = Column(Integer, ForeignKey("politicians.id"))
    committee_name = Column(String)
    subcommittee = Column(String, nullable=True)
    role = Column(String, nullable=True)                 # Chair, Ranking Member, Member
    oversight_sectors = Column(Text, nullable=True)      # Comma-separated sectors this committee oversees

    politician = relationship("Politician", back_populates="committees")


class AssetHolding(Base):
    __tablename__ = "asset_holdings"

    id = Column(Integer, primary_key=True, index=True)
    politician_id = Column(Integer, ForeignKey("politicians.id"), nullable=True)
    politician_name = Column(String, index=True)
    asset_name = Column(String)
    asset_category = Column(String, nullable=True)
    asset_type = Column(String, nullable=True)
    value_low = Column(Float, nullable=True)
    value_high = Column(Float, nullable=True)
    location = Column(String, nullable=True)
    year = Column(Integer, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)

    politician = relationship("Politician", back_populates="assets")


class IncomeSource(Base):
    __tablename__ = "income_sources"

    id = Column(Integer, primary_key=True, index=True)
    politician_id = Column(Integer, ForeignKey("politicians.id"), nullable=True)
    politician_name = Column(String, index=True)
    source_name = Column(String)
    income_type = Column(String, nullable=True)
    amount_low = Column(Float, nullable=True)
    amount_high = Column(Float, nullable=True)
    year = Column(Integer, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)

    politician = relationship("Politician", back_populates="incomes")


# ═══════════════════════════════════════════════════════
#  CEO / CORPORATE INSIDER TRACKING (SEC Form 4)
# ═══════════════════════════════════════════════════════

class CEOInsider(Base):
    __tablename__ = "ceo_insiders"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, index=True)
    company = Column(String, index=True)
    ticker = Column(String, index=True)
    title = Column(String)
    net_worth_estimate = Column(Float, nullable=True)
    photo_url = Column(String, nullable=True)
    bio = Column(Text, nullable=True)

    trades = relationship("CEOTrade", back_populates="ceo")


class CEOTrade(Base):
    __tablename__ = "ceo_trades"

    id = Column(Integer, primary_key=True, index=True)
    ceo_id = Column(Integer, ForeignKey("ceo_insiders.id"), nullable=True)
    ceo_name = Column(String, index=True)
    company = Column(String)
    ticker = Column(String, index=True)
    transaction_type = Column(String)
    shares = Column(Float)
    price_per_share = Column(Float)
    total_value = Column(Float)
    trade_date = Column(Date)
    filing_date = Column(Date)
    is_10b5_1 = Column(Boolean, default=False)
    sec_form_4_url = Column(String, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)

    ceo = relationship("CEOInsider", back_populates="trades")


# ═══════════════════════════════════════════════════════
#  TRUMP INNER CIRCLE & NETWORK
# ═══════════════════════════════════════════════════════

class TrumpMember(Base):
    __tablename__ = "trump_members"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, index=True)
    role_category = Column(String)
    title = Column(String)
    net_worth_estimate = Column(Float, nullable=True)
    primary_entity = Column(String, nullable=True)
    key_assets_summary = Column(Text, nullable=True)

    trades = relationship("TrumpTrade", back_populates="member")


class TrumpTrade(Base):
    __tablename__ = "trump_trades"

    id = Column(Integer, primary_key=True, index=True)
    member_id = Column(Integer, ForeignKey("trump_members.id"), nullable=True)
    member_name = Column(String, index=True)
    role_category = Column(String)
    asset_name = Column(String)
    ticker = Column(String, index=True, nullable=True)
    asset_category = Column(String)
    transaction_type = Column(String)
    amount_low = Column(Float, nullable=True)
    amount_high = Column(Float, nullable=True)
    raw_amount = Column(String, nullable=True)
    trade_date = Column(Date)
    disclosure_date = Column(Date)
    details = Column(Text, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)

    member = relationship("TrumpMember", back_populates="trades")


# ═══════════════════════════════════════════════════════
#  MACRO EVENTS (Legislation, Fed Policy, Geopolitical)
# ═══════════════════════════════════════════════════════

class LegislationEvent(Base):
    __tablename__ = "legislation_events"

    id = Column(Integer, primary_key=True, index=True)
    bill_name = Column(String, index=True)
    bill_number = Column(String, nullable=True)          # e.g. H.R.4346
    description = Column(Text)
    introduced_date = Column(Date)
    passed_date = Column(Date, nullable=True)
    signed_date = Column(Date, nullable=True)
    status = Column(String)                              # introduced, passed_house, passed_senate, signed, vetoed
    affected_sectors = Column(Text)                      # Comma-separated: Technology, Defense, Energy
    affected_tickers = Column(Text, nullable=True)       # Comma-separated: NVDA, INTC, AMD
    market_impact = Column(String, nullable=True)        # bullish, bearish, neutral
    impact_magnitude = Column(Integer, nullable=True)    # 1-10


class FedPolicyEvent(Base):
    __tablename__ = "fed_policy_events"

    id = Column(Integer, primary_key=True, index=True)
    event_date = Column(Date, index=True)
    event_type = Column(String)                          # rate_decision, qe, qt, speech, minutes
    fed_funds_rate = Column(Float, nullable=True)        # Target rate after decision
    rate_change_bps = Column(Integer, nullable=True)     # Change in basis points (+25, -50, 0)
    description = Column(Text)
    market_impact = Column(String, nullable=True)        # bullish, bearish, neutral
    sp500_reaction_pct = Column(Float, nullable=True)    # Same-day S&P 500 move


class GeopoliticalEvent(Base):
    __tablename__ = "geopolitical_events"

    id = Column(Integer, primary_key=True, index=True)
    event_date = Column(Date, index=True)
    event_name = Column(String)
    region = Column(String, nullable=True)               # Europe, Middle East, Asia-Pacific, Americas
    category = Column(String)                            # war, sanctions, tariffs, trade_deal, election, crisis
    description = Column(Text)
    affected_sectors = Column(Text, nullable=True)       # Comma-separated
    affected_tickers = Column(Text, nullable=True)
    market_impact = Column(String, nullable=True)
    severity = Column(Integer, nullable=True)            # 1-10


# ═══════════════════════════════════════════════════════
#  INSTITUTIONAL SMART MONEY (Hedge Funds & Sovereign Wealth)
# ═══════════════════════════════════════════════════════

class HedgeFund(Base):
    __tablename__ = "hedge_funds"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, index=True)
    manager = Column(String)
    aum = Column(Float, nullable=True)                   # Assets Under Management
    strategy = Column(String, nullable=True)             # macro, quant, activist, value, growth
    hq_location = Column(String, nullable=True)

    holdings = relationship("HedgeFundHolding", back_populates="fund")


class HedgeFundHolding(Base):
    __tablename__ = "hedge_fund_holdings"

    id = Column(Integer, primary_key=True, index=True)
    fund_id = Column(Integer, ForeignKey("hedge_funds.id"))
    fund_name = Column(String, index=True)
    ticker = Column(String, index=True)
    company_name = Column(String)
    shares = Column(Float)
    market_value = Column(Float)
    portfolio_pct = Column(Float, nullable=True)         # % of total portfolio
    change_type = Column(String)                         # new_position, increased, decreased, sold_all, unchanged
    change_pct = Column(Float, nullable=True)            # % change from previous quarter
    quarter = Column(String)                             # e.g. Q2 2025
    filing_date = Column(Date)
    sector = Column(String, nullable=True)

    fund = relationship("HedgeFund", back_populates="holdings")


class SovereignFund(Base):
    __tablename__ = "sovereign_funds"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, index=True)
    country = Column(String)
    aum = Column(Float, nullable=True)                   # in USD
    fund_type = Column(String, nullable=True)            # pension, stabilization, investment, reserve
    source_of_wealth = Column(String, nullable=True)     # oil, trade_surplus, pension_contributions

    allocations = relationship("SWFAllocation", back_populates="fund")


class SWFAllocation(Base):
    __tablename__ = "swf_allocations"

    id = Column(Integer, primary_key=True, index=True)
    fund_id = Column(Integer, ForeignKey("sovereign_funds.id"))
    fund_name = Column(String, index=True)
    asset_class = Column(String)                         # public_equity, fixed_income, real_estate, private_equity, infrastructure
    sector = Column(String, nullable=True)               # Technology, Energy, Healthcare
    region = Column(String, nullable=True)               # North America, Europe, Asia
    allocation_pct = Column(Float)                       # % of total fund
    market_value = Column(Float, nullable=True)
    quarter = Column(String)                             # e.g. Q2 2025
    trend = Column(String, nullable=True)                # increasing, decreasing, stable
    notable_holdings = Column(Text, nullable=True)       # Key tickers/companies

    fund = relationship("SovereignFund", back_populates="allocations")


# ═══════════════════════════════════════════════════════
#  LOBBYING & CAMPAIGN FINANCE
# ═══════════════════════════════════════════════════════

class LobbyingRecord(Base):
    __tablename__ = "lobbying_records"

    id = Column(Integer, primary_key=True, index=True)
    client_name = Column(String, index=True)             # Company or industry group
    ticker = Column(String, nullable=True, index=True)
    lobbying_firm = Column(String, nullable=True)
    sector = Column(String, nullable=True)
    amount = Column(Float)
    year = Column(Integer)
    quarter = Column(String, nullable=True)
    target_agency = Column(String, nullable=True)        # Congress, DOD, FDA, SEC, EPA
    issue_area = Column(String, nullable=True)           # defense, healthcare, tech_regulation, energy, finance
    politician_name = Column(String, nullable=True, index=True)  # Specific politician lobbied (if known)


# ═══════════════════════════════════════════════════════
#  SYSTEM
# ═══════════════════════════════════════════════════════

class DataSync(Base):
    __tablename__ = "data_syncs"

    id = Column(Integer, primary_key=True, index=True)
    source = Column(String)
    synced_at = Column(DateTime, default=datetime.utcnow)
    records_added = Column(Integer, default=0)
    status = Column(String, default="success")
    error_msg = Column(Text, nullable=True)
