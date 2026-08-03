"""
CongTracker — Comprehensive Seed Data Generator
Generates: Politicians + Committees, STOCK Act Trades, CEO Insiders, Trump Network,
Legislation Events, Fed Policy, Geopolitical Events, Hedge Fund 13F Holdings,
Sovereign Wealth Fund Allocations, Lobbying Records
"""
from datetime import date, timedelta
import random
import json

# ═══════════════════════════════════════════════════════
#  POLITICIANS (50+ members of Congress)
# ═══════════════════════════════════════════════════════

POLITICIAN_SEED_LIST = [
    # House Democrats
    ("Nancy Pelosi",              "House", "D", "CA", 120_000_000, 200_000_000),
    ("Josh Gottheimer",           "House", "D", "NJ",  15_000_000,  35_000_000),
    ("Ro Khanna",                 "House", "D", "CA",  27_000_000,  50_000_000),
    ("Susie Lee",                 "House", "D", "NV",  15_000_000,  30_000_000),
    ("Suzan DelBene",             "House", "D", "WA",  52_000_000,  85_000_000),
    ("Gilbert Cisneros",          "House", "D", "CA",  25_000_000,  40_000_000),
    ("Dean Phillips",             "House", "D", "MN",  60_000_000,  95_000_000),
    ("Earl Blumenauer",           "House", "D", "OR",   9_000_000,  18_000_000),
    ("Debbie Wasserman Schultz",  "House", "D", "FL",   1_500_000,   4_000_000),
    ("Steny Hoyer",               "House", "D", "MD",   2_000_000,   5_000_000),
    ("Debbie Dingell",            "House", "D", "MI",   4_000_000,  12_000_000),
    ("Lois Frankel",              "House", "D", "FL",   6_000_000,  14_000_000),
    ("Raja Krishnamoorthi",       "House", "D", "IL",   5_000_000,  10_000_000),

    # House Republicans
    ("Dan Crenshaw",              "House", "R", "TX",   2_000_000,   5_000_000),
    ("Marjorie Taylor Greene",    "House", "R", "GA",  11_000_000,  25_000_000),
    ("Michael McCaul",            "House", "R", "TX", 125_000_000, 200_000_000),
    ("Kevin Hern",                "House", "R", "OK",  40_000_000,  75_000_000),
    ("Victoria Spartz",           "House", "R", "IN",  10_000_000,  22_000_000),
    ("French Hill",               "House", "R", "AR",  14_000_000,  28_000_000),
    ("Vern Buchanan",             "House", "R", "FL", 110_000_000, 160_000_000),
    ("Dan Meuser",                "House", "R", "PA",  20_000_000,  45_000_000),
    ("Pat Fallon",                "House", "R", "TX",  18_000_000,  40_000_000),
    ("John Curtis",               "House", "R", "UT",   5_000_000,  12_000_000),
    ("Brian Mast",                "House", "R", "FL",   3_000_000,   8_000_000),
    ("Mike Garcia",               "House", "R", "CA",   2_000_000,   6_000_000),

    # Senate Democrats
    ("Mark Warner",               "Senate", "D", "VA", 215_000_000, 300_000_000),
    ("John Hickenlooper",         "Senate", "D", "CO",  25_000_000,  45_000_000),
    ("Sheldon Whitehouse",        "Senate", "D", "RI",  14_000_000,  28_000_000),
    ("Thomas Carper",             "Senate", "D", "DE",   6_000_000,  12_000_000),
    ("Gary Peters",               "Senate", "D", "MI",   5_000_000,  11_000_000),
    ("Jacky Rosen",               "Senate", "D", "NV",   3_000_000,   8_000_000),

    # Senate Republicans
    ("Tommy Tuberville",          "Senate", "R", "AL",  20_000_000,  40_000_000),
    ("Rick Scott",                "Senate", "R", "FL", 260_000_000, 500_000_000),
    ("Mitt Romney",               "Senate", "R", "UT", 175_000_000, 250_000_000),
    ("Mitch McConnell",           "Senate", "R", "KY",  35_000_000,  55_000_000),
    ("Bill Hagerty",              "Senate", "R", "TN",  75_000_000, 120_000_000),
    ("Ted Cruz",                  "Senate", "R", "TX",   4_000_000,  12_000_000),
    ("Tim Scott",                 "Senate", "R", "SC",   3_000_000,   8_000_000),
    ("Kyrsten Sinema",            "Senate", "I", "AZ",   1_000_000,   3_000_000),
    ("John Hoeven",               "Senate", "R", "ND",  25_000_000,  60_000_000),
    ("Steve Daines",              "Senate", "R", "MT",  30_000_000,  55_000_000),
]

# ═══════════════════════════════════════════════════════
#  COMMITTEE ASSIGNMENTS  (Phase 1)
# ═══════════════════════════════════════════════════════

COMMITTEE_ASSIGNMENTS = [
    ("Nancy Pelosi",            "Appropriations Committee",                   None,                    "Member",   "Defense, Finance"),
    ("Nancy Pelosi",            "Financial Services Committee",               None,                    "Member",   "Finance, Technology"),
    ("Josh Gottheimer",         "Financial Services Committee",               "Capital Markets",       "Member",   "Finance, Technology"),
    ("Ro Khanna",               "Armed Services Committee",                   None,                    "Member",   "Defense, Technology"),
    ("Ro Khanna",               "Oversight & Accountability Committee",       "Technology",            "Member",   "Technology"),
    ("Michael McCaul",          "Foreign Affairs Committee",                  None,                    "Chair",    "Defense, Foreign Policy"),
    ("Michael McCaul",          "Homeland Security Committee",                None,                    "Member",   "Defense, Cybersecurity"),
    ("Tommy Tuberville",        "Armed Services Committee",                   None,                    "Member",   "Defense"),
    ("Tommy Tuberville",        "Agriculture Committee",                      None,                    "Member",   "Agriculture, Commodities"),
    ("Mark Warner",             "Intelligence Committee",                     None,                    "Chair",    "Defense, Technology, Cybersecurity"),
    ("Mark Warner",             "Banking Committee",                          "Financial Institutions", "Member",  "Finance"),
    ("Rick Scott",              "Commerce, Science & Transportation Committee", None,                  "Member",   "Technology, Aerospace"),
    ("Rick Scott",              "Armed Services Committee",                   None,                    "Member",   "Defense"),
    ("Dan Crenshaw",            "Energy & Commerce Committee",                None,                    "Member",   "Energy, Healthcare"),
    ("Marjorie Taylor Greene",  "Homeland Security Committee",                None,                    "Member",   "Defense, Cybersecurity"),
    ("Suzan DelBene",           "Ways & Means Committee",                     None,                    "Ranking",  "Finance, Healthcare, Technology"),
    ("Kevin Hern",              "Ways & Means Committee",                     "Tax Policy",            "Member",   "Finance, Energy"),
    ("Victoria Spartz",         "Judiciary Committee",                        None,                    "Member",   "Technology, Law"),
    ("French Hill",             "Financial Services Committee",               "Digital Assets",        "Chair",    "Finance, Crypto, Technology"),
    ("Vern Buchanan",           "Ways & Means Committee",                     "Trade",                 "Member",   "Finance, Manufacturing"),
    ("Mitch McConnell",         "Appropriations Committee",                   "Defense",               "Ranking",  "Defense, Finance"),
    ("Mitt Romney",             "Foreign Relations Committee",                None,                    "Member",   "Foreign Policy, Defense"),
    ("Bill Hagerty",            "Banking Committee",                          None,                    "Member",   "Finance"),
    ("Bill Hagerty",            "Foreign Relations Committee",                None,                    "Member",   "Foreign Policy"),
    ("Ted Cruz",                "Commerce, Science & Transportation Committee", "Space & Technology",  "Ranking",  "Technology, Aerospace"),
    ("Ted Cruz",                "Judiciary Committee",                        None,                    "Member",   "Technology, Law"),
    ("Sheldon Whitehouse",      "Environment & Public Works Committee",       None,                    "Member",   "Energy, Environment"),
    ("Sheldon Whitehouse",      "Finance Committee",                          None,                    "Member",   "Finance, Healthcare"),
    ("John Hickenlooper",       "Energy & Natural Resources Committee",       None,                    "Member",   "Energy"),
    ("John Hickenlooper",       "Commerce, Science & Transportation Committee", None,                  "Member",  "Technology"),
    ("Susie Lee",               "Appropriations Committee",                   None,                    "Member",   "Defense, Finance, Energy"),
    ("Dan Meuser",              "Financial Services Committee",               None,                    "Member",   "Finance"),
    ("Pat Fallon",              "Armed Services Committee",                   None,                    "Member",   "Defense"),
    ("Tim Scott",               "Banking Committee",                          None,                    "Ranking",  "Finance"),
    ("Raja Krishnamoorthi",     "Intelligence Committee",                     None,                    "Member",   "Defense, Technology"),
    ("Gary Peters",             "Armed Services Committee",                   None,                    "Member",   "Defense, Technology"),
    ("Gary Peters",             "Commerce, Science & Transportation Committee", "Cybersecurity",       "Member",   "Technology, Cybersecurity"),
    ("Kyrsten Sinema",          "Finance Committee",                          None,                    "Member",   "Finance, Healthcare"),
]

# ═══════════════════════════════════════════════════════
#  TICKERS WITH SECTOR MAPPING
# ═══════════════════════════════════════════════════════

TICKER_SECTORS = {
    "NVDA": ("NVIDIA Corporation", "Equities", "Technology"),
    "MSFT": ("Microsoft Corporation", "Equities", "Technology"),
    "AAPL": ("Apple Inc.", "Equities", "Technology"),
    "AMZN": ("Amazon.com Inc.", "Equities", "Technology"),
    "GOOGL": ("Alphabet Inc. Class A", "Equities", "Technology"),
    "META": ("Meta Platforms Inc.", "Equities", "Technology"),
    "TSLA": ("Tesla Inc.", "Equities", "Technology"),
    "AMD":  ("Advanced Micro Devices", "Equities", "Technology"),
    "PLTR": ("Palantir Technologies", "Equities", "Technology"),
    "CRWD": ("CrowdStrike Holdings", "Equities", "Technology"),
    "COIN": ("Coinbase Global Inc.", "Equities", "Finance"),
    "LMT":  ("Lockheed Martin Corp.", "Equities", "Defense"),
    "RTX":  ("RTX Corporation (Raytheon)", "Equities", "Defense"),
    "NOC":  ("Northrop Grumman Corp.", "Equities", "Defense"),
    "GD":   ("General Dynamics Corp.", "Equities", "Defense"),
    "BA":   ("Boeing Company", "Equities", "Defense"),
    "UNH":  ("UnitedHealth Group", "Equities", "Healthcare"),
    "JNJ":  ("Johnson & Johnson", "Equities", "Healthcare"),
    "PFE":  ("Pfizer Inc.", "Equities", "Healthcare"),
    "MRNA": ("Moderna Inc.", "Equities", "Healthcare"),
    "LLY":  ("Eli Lilly & Co.", "Equities", "Healthcare"),
    "JPM":  ("JPMorgan Chase & Co.", "Equities", "Finance"),
    "GS":   ("Goldman Sachs Group", "Equities", "Finance"),
    "BAC":  ("Bank of America Corp.", "Equities", "Finance"),
    "V":    ("Visa Inc.", "Equities", "Finance"),
    "XOM":  ("Exxon Mobil Corporation", "Equities", "Energy"),
    "CVX":  ("Chevron Corporation", "Equities", "Energy"),
    "COP":  ("ConocoPhillips", "Equities", "Energy"),
    "OXY":  ("Occidental Petroleum", "Equities", "Energy"),
    "NEE":  ("NextEra Energy Inc.", "Equities", "Energy"),
    "BTC":  ("Bitcoin Digital Asset", "Crypto/Currency", "Crypto"),
    "ETH":  ("Ethereum Digital Currency", "Crypto/Currency", "Crypto"),
    "SOL":  ("Solana Token", "Crypto/Currency", "Crypto"),
    "EUR":  ("Euro Reserve Account", "Crypto/Currency", "Currency"),
    "CHF":  ("Swiss Franc Holding", "Crypto/Currency", "Currency"),
    "PROP": ("Real Estate Holdings", "Real Estate", "Real Estate"),
}

DISCLOSURE_RANGES = [
    (1_001, 15_000, "$1,001 - $15,000"),
    (15_001, 50_000, "$15,001 - $50,000"),
    (50_001, 100_000, "$50,001 - $100,000"),
    (100_001, 250_000, "$100,001 - $250,000"),
    (250_001, 500_000, "$250,001 - $500,000"),
    (500_001, 1_000_000, "$500,001 - $1,000,000"),
    (1_000_001, 5_000_000, "$1,000,001 - $5,000,000"),
]

# ═══════════════════════════════════════════════════════
#  CEO INSIDERS (SEC Form 4)
# ═══════════════════════════════════════════════════════

CEO_SEED_LIST = [
    ("Jensen Huang",   "NVIDIA Corporation",  "NVDA",  "CEO & Co-Founder",       115_000_000_000),
    ("Elon Musk",      "Tesla Inc.",           "TSLA",  "Chief Executive Officer", 240_000_000_000),
    ("Mark Zuckerberg","Meta Platforms Inc.",   "META",  "CEO & Chairman",          180_000_000_000),
    ("Jeff Bezos",     "Amazon.com Inc.",       "AMZN",  "Executive Chairman",      195_000_000_000),
    ("Satya Nadella",  "Microsoft Corp.",       "MSFT",  "CEO & Chairman",            1_200_000_000),
    ("Warren Buffett", "Berkshire Hathaway",    "BRK-A", "CEO & Chairman",          135_000_000_000),
    ("Jamie Dimon",    "JPMorgan Chase",        "JPM",   "CEO & Chairman",            2_200_000_000),
    ("Alex Karp",      "Palantir Technologies", "PLTR",  "CEO & Co-Founder",          3_800_000_000),
    ("Michael Dell",   "Dell Technologies",     "DELL",  "CEO & Chairman",          105_000_000_000),
    ("Larry Ellison",  "Oracle Corporation",    "ORCL",  "Chairman & CTO",          170_000_000_000),
    ("Tim Cook",       "Apple Inc.",            "AAPL",  "CEO",                       2_000_000_000),
    ("Lisa Su",        "AMD Inc.",              "AMD",   "CEO & Chair",               1_100_000_000),
    ("Sundar Pichai",  "Alphabet Inc.",         "GOOGL", "CEO",                       1_500_000_000),
    ("Andy Jassy",     "Amazon.com Inc.",       "AMZN",  "CEO & President",             500_000_000),
    ("Brian Moynihan", "Bank of America",       "BAC",   "CEO & Chairman",              200_000_000),
]

# ═══════════════════════════════════════════════════════
#  TRUMP INNER CIRCLE
# ═══════════════════════════════════════════════════════

TRUMP_NETWORK_MEMBERS = [
    ("Donald J. Trump",    "Family",           "47th US President & Trump Org Founder",          6_500_000_000, "Trump Org",                "Trump Media (DJT), Mar-a-Lago, Golf Resorts, World Liberty Financial Crypto"),
    ("Jared Kushner",      "Family",           "Affinity Partners Founder",                     1_200_000_000, "Affinity Partners",        "PE Fund ($3B AUM), Miami Real Estate, Israel/Saudi Deals"),
    ("Donald Trump Jr.",   "Family",           "Executive VP Trump Org / WLF Crypto Lead",        350_000_000, "Trump Organization",       "Trump Org Real Estate, World Liberty Financial (WLF)"),
    ("Eric Trump",         "Family",           "Executive VP Trump Org / WLF Crypto Lead",        350_000_000, "Trump Organization",       "Trump Golf & Commercial, WLF Crypto"),
    ("Ivanka Trump",       "Family",           "Former Senior Advisor",                           400_000_000, "IT Enterprises",           "Fashion Licensing, Real Estate, Investment Funds"),
    ("Elon Musk",          "Government/DOGE",  "DOGE Co-Lead & Tech Advisor",                 240_000_000_000, "Tesla / SpaceX / DOGE",    "Tesla (TSLA), SpaceX, xAI, X/Twitter, BTC, Starlink"),
    ("Vivek Ramaswamy",    "Government/DOGE",  "DOGE Co-Lead & Strive Founder",                1_000_000_000, "Strive Asset Mgmt",        "Roivant Sciences (ROIV), Strive Asset Management"),
    ("Howard Lutnick",     "Government/DOGE",  "Commerce Secretary & Transition Co-Chair",      2_000_000_000, "Cantor Fitzgerald",        "Cantor Fitzgerald, Tether (USDT) Custody, Real Estate"),
    ("Linda McMahon",      "Government/DOGE",  "Education Secretary & Transition Co-Chair",     2_500_000_000, "WWE / SBA",                "WWE Equity, Private Equity, Commercial Real Estate"),
    ("Robert F. Kennedy Jr.","Government/DOGE","HHS Secretary Nominee",                           15_000_000, "Children's Health Defense","Environmental Law Practice, Real Estate"),
    ("Peter Thiel",        "CEO/Donor/Ally",   "Founders Fund Partner",                       11_000_000_000, "Founders Fund",            "Palantir (PLTR), Bitcoin, Anduril, SpaceX"),
    ("John Paulson",       "CEO/Donor/Ally",   "Paulson & Co President",                       3_500_000_000, "Paulson & Co.",            "Gold, Puerto Rico Resorts, Equities"),
    ("Carl Icahn",         "CEO/Donor/Ally",   "Icahn Enterprises Chairman",                   6_000_000_000, "Icahn Enterprises",        "IEP, Energy, Commodities"),
    ("David Sacks",        "CEO/Donor/Ally",   "White House Tech & AI Tsar",                   1_200_000_000, "Craft Ventures",           "Solana (SOL), AI Startups, Craft Funds"),
    ("Marc Andreessen",    "CEO/Donor/Ally",   "a16z Co-Founder & Tech Advisor",               1_800_000_000, "Andreessen Horowitz",      "a16z Crypto & AI Funds, Coinbase (COIN)"),
    ("Steve Wynn",         "CEO/Donor/Ally",   "Wynn Resorts Founder",                         3_300_000_000, "Wynn Resorts",             "Casino & Luxury Real Estate"),
    ("Steve Schwarzman",   "CEO/Donor/Ally",   "Blackstone CEO",                              42_000_000_000, "Blackstone Group",         "Private Equity, Real Estate, Infrastructure"),
    ("Larry Fink",         "CEO/Donor/Ally",   "BlackRock CEO & Chairman",                     1_500_000_000, "BlackRock Inc.",           "World's largest asset manager ($10T AUM), ETFs, ESG"),
]

TRUMP_DEAL_TYPES = [
    ("Donald J. Trump",  "Family",          "Trump Media & Tech (DJT) Lockup Expiration",          "DJT",      "Media/Tech",      "purchase",           100_000_000, 500_000_000, "$100M - $500M"),
    ("Donald J. Trump",  "Family",          "World Liberty Financial (WLF) Crypto Governance",      "WLF",      "Crypto",          "purchase",             5_000_000,  25_000_000, "$5M - $25M"),
    ("Donald J. Trump",  "Family",          "Mar-a-Lago Renovation & Property Expansion",           "PROP",     "Real Estate",     "purchase",            20_000_000,  80_000_000, "$20M - $80M"),
    ("Jared Kushner",    "Family",          "Affinity Partners Saudi PIF Co-Investment",             "PE-KUSH",  "Private Equity",  "venture_investment",  50_000_000, 250_000_000, "$50M - $250M"),
    ("Jared Kushner",    "Family",          "Miami Indian Creek Island Property",                    "PROP-MIA", "Real Estate",     "purchase",            10_000_000,  50_000_000, "$10M - $50M"),
    ("Ivanka Trump",     "Family",          "IT Enterprises Real Estate Fund",                       "PROP-IVA", "Real Estate",     "venture_investment",   5_000_000,  25_000_000, "$5M - $25M"),
    ("Elon Musk",        "Government/DOGE", "SpaceX Federal Launch Contract Revenue",                "TSLA",     "Equities",        "purchase",           100_000_000, 500_000_000, "$100M - $500M"),
    ("Elon Musk",        "Government/DOGE", "xAI Supercomputer GPU Cluster (NVDA)",                  "NVDA",     "Equities",        "purchase",            50_000_000, 200_000_000, "$50M - $200M"),
    ("Elon Musk",        "Government/DOGE", "Bitcoin Treasury Holding Increase",                     "BTC",      "Crypto",          "purchase",            25_000_000, 100_000_000, "$25M - $100M"),
    ("Vivek Ramaswamy",  "Government/DOGE", "Roivant Sciences Biotech Option Exercise",              "ROIV",     "Equities",        "purchase",             5_000_000,  25_000_000, "$5M - $25M"),
    ("Howard Lutnick",   "Government/DOGE", "Cantor Fitzgerald Tether (USDT) Custody Expansion",     "USDT",     "Crypto/Currency", "purchase",           500_000_000,2_000_000_000,"$500M - $2B"),
    ("Peter Thiel",      "CEO/Donor/Ally",  "Founders Fund Defense Tech — Anduril Series F",         "ANDR",     "Private Equity",  "venture_investment",  20_000_000, 100_000_000, "$20M - $100M"),
    ("David Sacks",      "CEO/Donor/Ally",  "Solana (SOL) Ecosystem Venture Funding",                "SOL",      "Crypto",          "purchase",            10_000_000,  50_000_000, "$10M - $50M"),
    ("Marc Andreessen",  "CEO/Donor/Ally",  "a16z Crypto Fund IV Token Allocation",                  "BTC",      "Crypto",          "purchase",            50_000_000, 250_000_000, "$50M - $250M"),
    ("Steve Schwarzman", "CEO/Donor/Ally",  "Blackstone Data Center Infrastructure Acquisition",     "BX",       "Real Estate",     "purchase",           200_000_000, 800_000_000, "$200M - $800M"),
    ("John Paulson",     "CEO/Donor/Ally",  "Gold Reserve ETF Accumulation",                         "GLD",      "Equities",        "purchase",            25_000_000, 100_000_000, "$25M - $100M"),
    ("Carl Icahn",       "CEO/Donor/Ally",  "Occidental Petroleum Activist Stake Increase",          "OXY",      "Equities",        "purchase",            50_000_000, 200_000_000, "$50M - $200M"),
]

# ═══════════════════════════════════════════════════════
#  LEGISLATION EVENTS (Phase 2)
# ═══════════════════════════════════════════════════════

LEGISLATION_EVENTS = [
    ("CHIPS and Science Act",      "H.R.4346", "Provides $52.7B for domestic semiconductor manufacturing and R&D",                  "2022-01-25", "2022-07-28", "2022-08-09", "signed",        "Technology",            "NVDA,INTC,AMD,QCOM,TXN",   "bullish", 9),
    ("Inflation Reduction Act",    "H.R.5376", "$369B in energy security and climate change investments, drug price reform",         "2022-08-07", "2022-08-12", "2022-08-16", "signed",        "Energy, Healthcare",    "NEE,ENPH,FSLR,LLY,PFE",    "bullish", 8),
    ("Infrastructure Investment Act","H.R.3684","$1.2T for roads, bridges, broadband, clean water, EV charging",                     "2021-06-04", "2021-11-05", "2021-11-15", "signed",        "Infrastructure, Technology","CAT,VMC,TMUS,AMT",       "bullish", 8),
    ("RESTRICT Act (TikTok Ban)",  "S.686",    "Restricting foreign adversary tech platforms, potential TikTok ban",                  "2023-03-07", None,         None,         "introduced",    "Technology",            "META,SNAP,GOOGL",           "bullish", 6),
    ("AI Executive Order",         "EO-14110", "Safety standards for AI, reporting requirements for frontier models",                 "2023-10-30", "2023-10-30", "2023-10-30", "signed",        "Technology",            "NVDA,MSFT,GOOGL,META,PLTR", "neutral", 7),
    ("Secure AI Act",              "S.3312",   "Regulation framework for AI systems in critical infrastructure",                      "2024-03-15", None,         None,         "introduced",    "Technology, Defense",   "PLTR,NVDA,MSFT,CRWD",       "neutral", 5),
    ("Digital Asset Market Structure","H.R.4763","Framework for crypto regulation, SEC/CFTC jurisdiction clarity",                    "2023-07-20", "2024-05-22", None,         "passed_house",  "Finance, Crypto",       "COIN,MARA,RIOT,BTC",        "bullish", 7),
    ("Medicare Drug Price Negotiation","Part of IRA","Allows Medicare to negotiate prices for top 10 drugs",                           "2022-08-16", "2022-08-16", "2022-08-16", "signed",        "Healthcare",            "PFE,ABBV,JNJ,MRK,LLY",     "bearish", 7),
    ("National Defense Authorization Act FY2025","S.4638","$886B defense spending authorization",                                     "2024-06-14", "2024-12-20", "2024-12-23", "signed",        "Defense",               "LMT,RTX,NOC,GD,BA",        "bullish", 8),
    ("EARN IT Act",                "S.3538",   "Anti-encryption law targeting tech platforms",                                        "2022-02-10", None,         None,         "introduced",    "Technology",            "AAPL,GOOGL,META,MSFT",      "bearish", 4),
    ("Crypto Market Integrity Act","H.R.2681", "Anti-money laundering rules for cryptocurrency exchanges",                           "2023-04-18", None,         None,         "introduced",    "Finance, Crypto",       "COIN,BTC,ETH",              "bearish", 5),
    ("Federal Reserve Reform Act", "S.2903",   "Prohibits Fed officials from trading individual stocks",                              "2022-01-18", None,         None,         "introduced",    "Finance",               "JPM,GS,BAC",                "neutral", 3),
    ("BIOSECURE Act",              "H.R.8333", "Restricts US agencies from contracting with Chinese biotech firms",                   "2024-01-25", "2024-09-09", None,         "passed_house",  "Healthcare, Technology","WXS,TMO,DHR,ILMN",          "bullish", 6),
    ("Protecting Americans from Foreign Adversary Apps","H.R.7521","TikTok divestiture mandate",                                      "2024-03-05", "2024-04-24", "2024-04-24", "signed",        "Technology",            "META,SNAP,GOOGL,PINS",      "bullish", 7),
    ("SALT Cap Repeal Proposal",   "H.R.5765", "Raises SALT deduction cap from $10K to $80K",                                        "2023-09-28", None,         None,         "introduced",    "Real Estate, Finance",  "PROP,REIT",                 "bullish", 4),
]

# ═══════════════════════════════════════════════════════
#  FEDERAL RESERVE POLICY EVENTS (Phase 2)
# ═══════════════════════════════════════════════════════

FED_POLICY_EVENTS = [
    ("2022-03-16", "rate_decision",  0.50, 25,   "First rate hike since 2018; begins tightening cycle",              "bearish", -1.2),
    ("2022-05-04", "rate_decision",  1.00, 50,   "50 bps hike; largest since 2000",                                  "bearish", -3.6),
    ("2022-06-15", "rate_decision",  1.75, 75,   "75 bps hike; inflation at 9.1% — most aggressive since 1994",      "bearish", -1.7),
    ("2022-07-27", "rate_decision",  2.50, 75,   "Second consecutive 75 bps hike",                                   "neutral",  2.6),
    ("2022-09-21", "rate_decision",  3.25, 75,   "Third consecutive 75 bps hike; recession fears grow",              "bearish", -1.7),
    ("2022-11-02", "rate_decision",  4.00, 75,   "Fourth 75 bps hike; fastest tightening in 40 years",              "neutral",  1.3),
    ("2022-12-14", "rate_decision",  4.50, 50,   "Steps down to 50 bps; signals possible slowdown",                  "bullish",  0.8),
    ("2023-02-01", "rate_decision",  4.75, 25,   "25 bps hike; smallest in a year",                                  "bullish",  1.1),
    ("2023-03-22", "rate_decision",  5.00, 25,   "Hike despite SVB collapse; banking crisis concerns",               "bearish", -1.6),
    ("2023-05-03", "rate_decision",  5.25, 25,   "Signals possible pause; inflation trending down",                  "neutral",  0.3),
    ("2023-06-14", "rate_decision",  5.25, 0,    "First PAUSE since hiking cycle began — 'skip' language used",      "bullish",  1.2),
    ("2023-07-26", "rate_decision",  5.50, 25,   "Final hike of cycle; rates at 22-year high",                       "neutral", -0.1),
    ("2023-09-20", "rate_decision",  5.50, 0,    "Hold; dot plot signals one more possible hike",                    "neutral", -1.2),
    ("2023-12-13", "rate_decision",  5.50, 0,    "Hold; pivots dovish — signals 3 cuts in 2024",                     "bullish",  1.4),
    ("2024-03-20", "rate_decision",  5.50, 0,    "Hold; maintains 3-cut projection despite sticky inflation",        "neutral",  0.6),
    ("2024-06-12", "rate_decision",  5.50, 0,    "Hold; reduces 2024 cut forecast to 1",                             "bearish", -0.4),
    ("2024-09-18", "rate_decision",  5.00, -50,  "FIRST CUT: surprise 50 bps; signals easing cycle begins",          "bullish",  1.7),
    ("2024-11-07", "rate_decision",  4.75, -25,  "25 bps cut; gradual easing continues",                             "bullish",  0.7),
    ("2024-12-18", "rate_decision",  4.50, -25,  "Third cut; projects slower pace in 2025",                          "neutral", -0.3),
    ("2025-01-29", "rate_decision",  4.50, 0,    "PAUSE: holds rates steady; tariff uncertainty cited",              "neutral", -0.5),
    ("2025-03-19", "rate_decision",  4.50, 0,    "Hold; tariff inflation concerns dominate discussion",              "bearish", -0.8),
    ("2025-06-18", "rate_decision",  4.25, -25,  "Resumes cutting; labor market softening",                          "bullish",  1.2),
    ("2025-09-17", "qt",             4.00, -25,  "Cut + signals end of quantitative tightening",                     "bullish",  1.8),
]

# ═══════════════════════════════════════════════════════
#  GEOPOLITICAL EVENTS (Phase 2)
# ═══════════════════════════════════════════════════════

GEOPOLITICAL_EVENTS = [
    ("2022-02-24", "Russia Invades Ukraine",                  "Europe",       "war",         "Full-scale Russian invasion; energy & commodity crisis",           "Defense, Energy",  "LMT,RTX,XOM,CVX",   "bearish", 10),
    ("2022-08-02", "Pelosi Taiwan Visit",                     "Asia-Pacific", "crisis",      "Speaker Pelosi visits Taiwan; China conducts military drills",     "Technology, Defense", "NVDA,TSM,LMT",    "bearish", 7),
    ("2022-10-07", "US Chip Export Ban to China",             "Asia-Pacific", "sanctions",   "Sweeping semiconductor export controls targeting China",           "Technology",       "NVDA,AMD,ASML,LRCX", "bearish", 9),
    ("2023-01-01", "BRICS Expansion Announced",               "Global",       "trade_deal",  "Saudi Arabia, UAE, Egypt, Ethiopia, Iran invited to join BRICS",   "Energy, Finance",  "XOM,CVX,GLD",        "neutral", 6),
    ("2023-04-04", "OPEC+ Surprise Production Cut",           "Middle East",  "crisis",      "OPEC+ announces 1.16M bpd cut; oil spikes",                       "Energy",           "XOM,CVX,COP,OXY",   "bullish", 7),
    ("2023-10-07", "Hamas-Israel War Begins",                 "Middle East",  "war",         "Hamas attacks Israel; major escalation in Middle East",            "Defense, Energy",  "LMT,RTX,XOM,GLD",   "bearish", 9),
    ("2024-01-12", "US Strikes Houthis in Yemen",             "Middle East",  "war",         "US military strikes Houthi positions; Red Sea shipping disrupted", "Defense, Energy",  "LMT,RTX,ZIM",        "bearish", 7),
    ("2024-04-13", "Iran Drone Attack on Israel",             "Middle East",  "war",         "Iran launches 300+ drones/missiles at Israel; first direct attack","Defense",          "LMT,RTX,NOC,BA",    "bearish", 9),
    ("2024-04-24", "TikTok Ban Signed Into Law",              "Americas",     "sanctions",   "President signs bill forcing TikTok sale or ban within 270 days",  "Technology",       "META,SNAP,GOOGL",    "bullish", 6),
    ("2024-08-05", "Japan Carry Trade Unwind",                "Asia-Pacific", "crisis",      "BOJ rate hike triggers global carry trade unwind; Nikkei -12%",    "Finance",          "JPM,GS,BAC",         "bearish", 8),
    ("2025-01-20", "Trump Inauguration",                      "Americas",     "election",    "Trump begins 2nd term; executive orders on tariffs, DOGE",         "Finance, Energy",  "DJT,TSLA,XOM",       "bullish", 8),
    ("2025-02-04", "25% Tariffs on Canada & Mexico",          "Americas",     "tariffs",     "US imposes broad tariffs; supply chain disruption fears",          "Manufacturing",    "GM,F,CAT",            "bearish", 8),
    ("2025-02-10", "25% Steel & Aluminum Tariffs",            "Global",       "tariffs",     "Universal 25% tariff on all steel and aluminum imports",           "Manufacturing",    "NUE,X,AA",            "bearish", 7),
    ("2025-04-02", "Liberation Day Tariffs",                  "Global",       "tariffs",     "Reciprocal tariffs on 185 countries; 10% baseline minimum",        "Finance, Technology","SPY,QQQ,AAPL",     "bearish", 10),
    ("2025-04-09", "90-Day Tariff Pause (Most Countries)",    "Global",       "trade_deal",  "Trump pauses reciprocal tariffs for 90 days; markets rally 12%",  "Finance, Technology","SPY,QQQ,NVDA",     "bullish", 9),
    ("2025-05-12", "US-China 90-Day Tariff Truce",            "Asia-Pacific", "trade_deal",  "US reduces China tariffs from 145% to 30%; China reciprocates",   "Technology, Finance","AAPL,NVDA,AMZN",   "bullish", 9),
    ("2025-07-08", "Russia-Ukraine Ceasefire Talks",           "Europe",       "trade_deal",  "First formal ceasefire negotiations begin in Istanbul",            "Defense, Energy",  "LMT,RTX,XOM,NG",     "bullish", 7),
]

# ═══════════════════════════════════════════════════════
#  HEDGE FUNDS & 13F FILINGS (Phase 3)
# ═══════════════════════════════════════════════════════

HEDGE_FUND_LIST = [
    ("Bridgewater Associates",     "Ray Dalio / Nir Bar Dea",      235_000_000_000, "macro",    "Westport, CT"),
    ("Citadel LLC",                "Ken Griffin",                  63_000_000_000,  "quant",    "Miami, FL"),
    ("Renaissance Technologies",   "Jim Simons (Legacy)",          55_000_000_000,  "quant",    "East Setauket, NY"),
    ("Two Sigma Investments",      "John Overdeck & David Siegel", 60_000_000_000,  "quant",    "New York, NY"),
    ("Millennium Management",      "Israel Englander",             62_000_000_000,  "multi",    "New York, NY"),
    ("D.E. Shaw & Co.",            "David Shaw",                   55_000_000_000,  "quant",    "New York, NY"),
    ("Point72 Asset Management",   "Steve Cohen",                  35_000_000_000,  "multi",    "Stamford, CT"),
    ("Elliott Management",         "Paul Singer",                  65_000_000_000,  "activist", "West Palm Beach, FL"),
    ("Tiger Global Management",    "Chase Coleman",                30_000_000_000,  "growth",   "New York, NY"),
    ("Pershing Square Capital",    "Bill Ackman",                  18_000_000_000,  "activist", "New York, NY"),
    ("Appaloosa Management",       "David Tepper",                 20_000_000_000,  "value",    "Miami Beach, FL"),
    ("Soros Fund Management",      "George Soros (Legacy)",        25_000_000_000,  "macro",    "New York, NY"),
    ("Berkshire Hathaway",         "Warren Buffett",              980_000_000_000,  "value",    "Omaha, NE"),
    ("ARK Invest",                 "Cathie Wood",                   8_000_000_000,  "growth",   "St. Petersburg, FL"),
    ("Coatue Management",          "Philippe Laffont",             20_000_000_000,  "growth",   "New York, NY"),
]

HF_HOLDING_TEMPLATES = [
    # (fund_name, ticker, company, shares, value, pct, change, change_pct, sector)
    ("Bridgewater Associates",    "NVDA","NVIDIA",           8_500_000,  1_100_000_000, 4.7, "increased",    35.0, "Technology"),
    ("Bridgewater Associates",    "AAPL","Apple",           12_000_000,  2_640_000_000, 11.2,"decreased",   -12.0, "Technology"),
    ("Bridgewater Associates",    "GLD", "SPDR Gold Trust",  9_000_000,  1_800_000_000, 7.7, "increased",    20.0, "Commodities"),
    ("Bridgewater Associates",    "JNJ", "Johnson & Johnson",5_000_000,    800_000_000, 3.4, "unchanged",     0.0, "Healthcare"),
    ("Citadel LLC",               "NVDA","NVIDIA",          15_000_000,  1_950_000_000, 3.1, "increased",    42.0, "Technology"),
    ("Citadel LLC",               "META","Meta Platforms",  10_000_000,  5_000_000_000, 7.9, "increased",    18.0, "Technology"),
    ("Citadel LLC",               "TSLA","Tesla",            8_000_000,  2_000_000_000, 3.2, "new_position",  0.0, "Technology"),
    ("Citadel LLC",               "JPM", "JPMorgan Chase",   6_000_000,  1_200_000_000, 1.9, "decreased",    -8.0, "Finance"),
    ("Renaissance Technologies",  "NVDA","NVIDIA",           5_000_000,    650_000_000, 1.2, "increased",    55.0, "Technology"),
    ("Renaissance Technologies",  "AAPL","Apple",            7_000_000,  1_540_000_000, 2.8, "decreased",   -15.0, "Technology"),
    ("Renaissance Technologies",  "PFE", "Pfizer",          20_000_000,    560_000_000, 1.0, "new_position",  0.0, "Healthcare"),
    ("Berkshire Hathaway",        "AAPL","Apple",          905_000_000,199_000_000_000,28.0, "decreased",    -2.0, "Technology"),
    ("Berkshire Hathaway",        "BAC", "Bank of America",680_000_000, 27_000_000_000, 3.8, "decreased",   -20.0, "Finance"),
    ("Berkshire Hathaway",        "OXY", "Occidental Petroleum",248_000_000,14_000_000_000,2.0,"increased",  5.0, "Energy"),
    ("Berkshire Hathaway",        "CVX", "Chevron",         110_000_000, 18_000_000_000, 2.5, "unchanged",    0.0, "Energy"),
    ("Tiger Global Management",   "META","Meta Platforms",   4_000_000,  2_000_000_000, 6.7, "increased",    25.0, "Technology"),
    ("Tiger Global Management",   "MSFT","Microsoft",        3_000_000,  1_260_000_000, 4.2, "increased",    10.0, "Technology"),
    ("Pershing Square Capital",   "GOOGL","Alphabet",        6_500_000,  1_100_000_000, 6.1, "new_position",  0.0, "Technology"),
    ("Pershing Square Capital",   "UNH", "UnitedHealth",     2_500_000,  1_375_000_000, 7.6, "unchanged",     0.0, "Healthcare"),
    ("Soros Fund Management",     "TSLA","Tesla",            3_000_000,    750_000_000, 3.0, "new_position",  0.0, "Technology"),
    ("Soros Fund Management",     "NVDA","NVIDIA",           2_000_000,    260_000_000, 1.0, "increased",    80.0, "Technology"),
    ("ARK Invest",                "TSLA","Tesla",           12_000_000,  3_000_000_000,37.5, "increased",     5.0, "Technology"),
    ("ARK Invest",                "COIN","Coinbase",         8_000_000,  1_600_000_000,20.0, "increased",    12.0, "Finance"),
    ("ARK Invest",                "PLTR","Palantir",        10_000_000,    650_000_000, 8.1, "increased",    15.0, "Technology"),
    ("Elliott Management",        "PINS","Pinterest",       20_000_000,    700_000_000, 1.1, "new_position",  0.0, "Technology"),
    ("Point72 Asset Management",  "AMZN","Amazon",           4_000_000,    800_000_000, 2.3, "increased",    22.0, "Technology"),
    ("Coatue Management",         "NVDA","NVIDIA",           6_000_000,    780_000_000, 3.9, "increased",    30.0, "Technology"),
    ("Coatue Management",         "META","Meta Platforms",   3_500_000,  1_750_000_000, 8.8, "unchanged",     0.0, "Technology"),
]

# ═══════════════════════════════════════════════════════
#  SOVEREIGN WEALTH FUNDS (Phase 3)
# ═══════════════════════════════════════════════════════

SWF_LIST = [
    ("Norway Government Pension Fund Global",  "Norway",         1_700_000_000_000, "pension",        "oil"),
    ("China Investment Corporation (CIC)",      "China",          1_350_000_000_000, "investment",     "trade_surplus"),
    ("Abu Dhabi Investment Authority (ADIA)",    "UAE",           990_000_000_000,   "investment",     "oil"),
    ("Saudi Public Investment Fund (PIF)",       "Saudi Arabia",  930_000_000_000,   "investment",     "oil"),
    ("Kuwait Investment Authority",              "Kuwait",        800_000_000_000,   "stabilization",  "oil"),
    ("GIC Private Limited",                      "Singapore",     770_000_000_000,   "investment",     "trade_surplus"),
    ("Hong Kong Monetary Authority",             "Hong Kong",     580_000_000_000,   "reserve",        "trade_surplus"),
    ("Temasek Holdings",                         "Singapore",     380_000_000_000,   "investment",     "trade_surplus"),
    ("Qatar Investment Authority",                "Qatar",        475_000_000_000,   "investment",     "oil"),
    ("National Council for Social Security Fund","China",         325_000_000_000,   "pension",        "pension_contributions"),
]

SWF_ALLOCATION_TEMPLATES = [
    ("Norway Government Pension Fund Global",  "public_equity",  "Technology",     "North America", 32.0, 544_000_000_000, "increasing", "AAPL, MSFT, NVDA, AMZN, META"),
    ("Norway Government Pension Fund Global",  "public_equity",  "Finance",        "Global",        18.0, 306_000_000_000, "stable",     "JPM, BAC, GS, HSBC"),
    ("Norway Government Pension Fund Global",  "fixed_income",   None,             "Global",        28.0, 476_000_000_000, "decreasing", "US Treasuries, EU Govt Bonds"),
    ("Norway Government Pension Fund Global",  "real_estate",    None,             "Global",         5.0,  85_000_000_000, "stable",     "NYC, London, Tokyo Commercial RE"),
    ("Saudi Public Investment Fund (PIF)",      "public_equity",  "Technology",     "North America", 15.0, 139_500_000_000,"increasing", "NVDA, MSFT, AMZN, Lucid Motors"),
    ("Saudi Public Investment Fund (PIF)",      "private_equity", "Entertainment",  "Global",        12.0, 111_600_000_000,"increasing", "WWE, LIV Golf, Esports Investments"),
    ("Saudi Public Investment Fund (PIF)",      "infrastructure", "Energy",         "Middle East",   20.0, 186_000_000_000,"increasing", "NEOM City, Green Hydrogen"),
    ("Saudi Public Investment Fund (PIF)",      "public_equity",  "Gaming",         "Global",         8.0,  74_400_000_000,"increasing", "Nintendo, Capcom, EA, Take-Two"),
    ("China Investment Corporation (CIC)",       "public_equity",  "Technology",     "Asia",          25.0, 337_500_000_000,"stable",     "Alibaba, Tencent, BYD"),
    ("China Investment Corporation (CIC)",       "infrastructure", "Infrastructure", "Global",        18.0, 243_000_000_000,"increasing", "Belt & Road, Ports, Railways"),
    ("China Investment Corporation (CIC)",       "public_equity",  "Finance",        "Global",        12.0, 162_000_000_000,"decreasing", "ICBC, CCB, BOC"),
    ("Abu Dhabi Investment Authority (ADIA)",     "public_equity",  "Technology",     "North America", 20.0, 198_000_000_000,"increasing", "AAPL, GOOGL, MSFT, NVDA"),
    ("Abu Dhabi Investment Authority (ADIA)",     "private_equity", None,             "Global",        15.0, 148_500_000_000,"increasing", "KKR, Blackstone co-investments"),
    ("GIC Private Limited",                       "public_equity",  "Technology",     "North America", 22.0, 169_400_000_000,"increasing", "MSFT, AMZN, NVDA"),
    ("GIC Private Limited",                       "real_estate",    None,             "Global",        12.0,  92_400_000_000,"stable",     "NYC, London, Sydney Properties"),
    ("Temasek Holdings",                          "public_equity",  "Technology",     "Asia",          28.0, 106_400_000_000,"increasing", "Sea Ltd, Grab, ByteDance (pre-IPO)"),
    ("Temasek Holdings",                          "public_equity",  "Finance",        "Asia",          20.0,  76_000_000_000,"stable",     "DBS, OCBC, AIA"),
    ("Qatar Investment Authority",                 "public_equity",  "Finance",        "Europe",        18.0,  85_500_000_000,"stable",     "Barclays, Credit Suisse, Deutsche Bank"),
    ("Qatar Investment Authority",                 "real_estate",    None,             "Europe",        15.0,  71_250_000_000,"increasing", "London Canary Wharf, The Shard"),
]

# ═══════════════════════════════════════════════════════
#  LOBBYING RECORDS (Phase 4)
# ═══════════════════════════════════════════════════════

LOBBYING_SEED = [
    ("Meta Platforms Inc.",   "META", "Invariant LLC",    "Technology",  20_770_000, 2024, "Q1-Q4", "Congress, FTC",        "tech_regulation",  "Nancy Pelosi"),
    ("Amazon.com Inc.",       "AMZN", "Akin Gump",        "Technology",  21_400_000, 2024, "Q1-Q4", "Congress, FTC, DOJ",   "tech_regulation",  "Mark Warner"),
    ("Apple Inc.",            "AAPL", "Fierce Govt Rel.", "Technology",   9_800_000, 2024, "Q1-Q4", "Congress, DOJ",        "tech_regulation",  None),
    ("Alphabet / Google",     "GOOGL","Cassidy & Assoc.", "Technology",  13_600_000, 2024, "Q1-Q4", "Congress, FTC, DOJ",   "tech_regulation",  None),
    ("NVIDIA Corporation",    "NVDA", "Brownstein Hyatt", "Technology",   7_200_000, 2024, "Q1-Q4", "Congress, Commerce",   "tech_regulation",  "French Hill"),
    ("Lockheed Martin",       "LMT",  "In-house",        "Defense",     12_500_000, 2024, "Q1-Q4", "Congress, DOD",        "defense",          "Michael McCaul"),
    ("RTX Corporation",       "RTX",  "In-house",        "Defense",      8_900_000, 2024, "Q1-Q4", "Congress, DOD",        "defense",          "Ro Khanna"),
    ("Northrop Grumman",      "NOC",  "In-house",        "Defense",      7_500_000, 2024, "Q1-Q4", "Congress, DOD, NASA",  "defense",          "Tommy Tuberville"),
    ("Boeing Company",        "BA",   "In-house",        "Defense",     10_200_000, 2024, "Q1-Q4", "Congress, DOD, FAA",   "defense",          "Rick Scott"),
    ("UnitedHealth Group",    "UNH",  "In-house",        "Healthcare",   8_100_000, 2024, "Q1-Q4", "Congress, HHS, CMS",   "healthcare",       "Sheldon Whitehouse"),
    ("Pfizer Inc.",           "PFE",  "In-house",        "Healthcare",  11_300_000, 2024, "Q1-Q4", "Congress, FDA, HHS",   "healthcare",       None),
    ("Eli Lilly & Co.",       "LLY",  "In-house",        "Healthcare",   9_400_000, 2024, "Q1-Q4", "Congress, FDA",        "healthcare",       "Kyrsten Sinema"),
    ("JPMorgan Chase",        "JPM",  "In-house",        "Finance",      8_700_000, 2024, "Q1-Q4", "Congress, SEC, CFTC",  "finance",          "Tim Scott"),
    ("Goldman Sachs",         "GS",   "In-house",        "Finance",      5_200_000, 2024, "Q1-Q4", "Congress, SEC",        "finance",          "Bill Hagerty"),
    ("Exxon Mobil",           "XOM",  "In-house",        "Energy",      10_100_000, 2024, "Q1-Q4", "Congress, EPA, DOE",   "energy",           "Dan Crenshaw"),
    ("Chevron Corporation",   "CVX",  "In-house",        "Energy",       9_800_000, 2024, "Q1-Q4", "Congress, EPA, DOE",   "energy",           "John Hickenlooper"),
    ("Coinbase Global",       "COIN", "In-house",        "Finance",      3_400_000, 2024, "Q1-Q4", "Congress, SEC, CFTC",  "finance",          "French Hill"),
    ("Palantir Technologies", "PLTR", "In-house",        "Technology",   2_800_000, 2024, "Q1-Q4", "Congress, DOD, IC",    "defense",          "Mark Warner"),
    ("Tesla Inc.",            "TSLA", "In-house",        "Technology",   3_100_000, 2024, "Q1-Q4", "Congress, NHTSA, EPA", "tech_regulation",  None),
    ("Moderna Inc.",          "MRNA", "In-house",        "Healthcare",   4_600_000, 2024, "Q1-Q4", "Congress, FDA, BARDA", "healthcare",       None),
]


# ═══════════════════════════════════════════════════════
#  SUSPICION SCORE ENGINE
# ═══════════════════════════════════════════════════════

# Maps committee oversight sectors to tickers
SECTOR_TICKER_MAP = {
    "Technology":    ["NVDA","MSFT","AAPL","AMZN","GOOGL","META","TSLA","AMD","PLTR","CRWD","COIN"],
    "Defense":       ["LMT","RTX","NOC","GD","BA"],
    "Healthcare":    ["UNH","JNJ","PFE","MRNA","LLY"],
    "Finance":       ["JPM","GS","BAC","V","COIN"],
    "Energy":        ["XOM","CVX","COP","OXY","NEE"],
    "Crypto":        ["BTC","ETH","SOL","COIN"],
    "Real Estate":   ["PROP"],
}


def compute_suspicion_score(trade_dict, committee_sectors_set):
    """Compute a 0-100 suspicion score for a trade."""
    score = 0
    flags = []

    ticker = trade_dict.get("ticker", "")
    sector = trade_dict.get("sector", "")

    # 1. Committee-sector alignment (+30)
    if sector and sector in committee_sectors_set:
        score += 30
        flags.append(f"Trades in sector ({sector}) overseen by their committee")

    # 2. Ticker-committee direct overlap (+15 on top)
    for cs in committee_sectors_set:
        tickers_for_sector = SECTOR_TICKER_MAP.get(cs, [])
        if ticker in tickers_for_sector:
            score += 15
            flags.append(f"Ticker {ticker} directly under committee jurisdiction")
            break

    # 3. Late disclosure penalty (+20)
    delay = trade_dict.get("days_to_disclose", 0)
    if delay and delay > 45:
        score += 20
        flags.append(f"Filed {delay} days late (STOCK Act requires 45 days)")
    elif delay and delay > 30:
        score += 8
        flags.append(f"Filed {delay} days after trade (approaching deadline)")

    # 4. Large trade size (+15)
    amt = trade_dict.get("amount_high", 0)
    if amt and amt >= 1_000_000:
        score += 15
        flags.append(f"Large position: {trade_dict.get('raw_amount','$1M+')}")
    elif amt and amt >= 500_000:
        score += 8
        flags.append(f"Significant position: {trade_dict.get('raw_amount','$500K+')}")

    # 5. Options trade (+10)
    if trade_dict.get("option_type"):
        score += 10
        flags.append(f"Leveraged {trade_dict['option_type']} option trade")

    return min(score, 100), json.dumps(flags)


# ═══════════════════════════════════════════════════════
#  MASTER GENERATOR
# ═══════════════════════════════════════════════════════

def generate_comprehensive_dataset(total_trades_count: int = 1800):
    """Generates ALL datasets for the complete financial intelligence platform."""
    random.seed(42)
    start_date = date(2020, 1, 15)
    today = date(2026, 8, 1)

    # ── Politicians ───────────────────────────────────
    politicians = []
    for name, chamber, party, state, nw_low, nw_high in POLITICIAN_SEED_LIST:
        politicians.append({
            "name": name, "chamber": chamber, "party": party, "state": state,
            "net_worth_low": float(nw_low), "net_worth_high": float(nw_high), "net_worth_year": 2024,
            "assets": [
                {"asset_name": f"{state} Real Estate Property", "asset_category": "Real Estate",
                 "value_low": nw_low*0.2, "value_high": nw_high*0.25, "location": f"State of {state}"},
                {"asset_name": "Equities Portfolio", "asset_category": "Equities",
                 "value_low": nw_low*0.4, "value_high": nw_high*0.45, "location": "US Markets"}
            ],
            "incomes": [{"source_name": "Congressional Salary", "income_type": "Salary",
                         "amount_low": 174000.0, "amount_high": 174000.0, "year": 2024}]
        })

    # Build committee sector lookup per politician
    pol_committee_sectors = {}
    for ca in COMMITTEE_ASSIGNMENTS:
        pol_name = ca[0]
        sectors = ca[4] if ca[4] else ""
        if pol_name not in pol_committee_sectors:
            pol_committee_sectors[pol_name] = set()
        for s in sectors.split(","):
            s = s.strip()
            if s:
                pol_committee_sectors[pol_name].add(s)

    # ── Trades with suspicion scoring ─────────────────
    trades = []
    high_vol = ["Nancy Pelosi","Tommy Tuberville","Josh Gottheimer","Ro Khanna",
                "Michael McCaul","Susie Lee","Mark Warner","Rick Scott","Dan Crenshaw",
                "Marjorie Taylor Greene","French Hill","Ted Cruz","Victoria Spartz"]
    ticker_keys = list(TICKER_SECTORS.keys())

    for i in range(total_trades_count):
        pol_tuple = random.choice([p for p in POLITICIAN_SEED_LIST if p[0] in high_vol]) \
                    if random.random() < 0.50 else random.choice(POLITICIAN_SEED_LIST)
        name, chamber, party, state, _, _ = pol_tuple
        tk = random.choice(ticker_keys)
        desc, category, sector = TICKER_SECTORS[tk]

        r = random.random()
        ttype = "purchase" if r < 0.55 else ("sale" if r < 0.93 else "exchange")
        amt_low, amt_high, raw_amt = random.choice(DISCLOSURE_RANGES)

        t_date = start_date + timedelta(days=random.randint(0, (today - start_date).days))
        delay = random.randint(3, 40) if random.random() > 0.15 else random.randint(46, 120)

        # Options: 12% of trades are options
        opt_type = None
        strike = None
        expiry = None
        atype = "Stock"
        if random.random() < 0.12 and category == "Equities":
            opt_type = random.choice(["call", "put"])
            strike = round(random.uniform(50, 800), 2)
            expiry = t_date + timedelta(days=random.choice([30, 60, 90, 180, 365]))
            atype = f"{opt_type.title()} Option"

        trade_dict = {
            "politician_name": name, "chamber": chamber,
            "ticker": tk if category != "Real Estate" else "PROP",
            "asset_description": desc, "asset_type": atype, "asset_category": category,
            "sector": sector, "transaction_type": ttype,
            "amount_low": float(amt_low), "amount_high": float(amt_high), "raw_amount": raw_amt,
            "trade_date": t_date, "disclosure_date": t_date + timedelta(days=delay),
            "days_to_disclose": delay,
            "option_type": opt_type, "strike_price": strike, "expiry_date": expiry,
            "source_url": "https://disclosures-clerk.house.gov" if chamber == "House" else "https://efdsearch.senate.gov",
        }

        # Compute suspicion
        pol_sectors = pol_committee_sectors.get(name, set())
        sus_score, sus_flags = compute_suspicion_score(trade_dict, pol_sectors)
        trade_dict["suspicion_score"] = sus_score
        trade_dict["suspicion_flags"] = sus_flags

        trades.append(trade_dict)

    # ── CEO Insiders ──────────────────────────────────
    ceos = []
    ceo_trades = []
    for c_name, c_company, c_ticker, c_title, c_nw in CEO_SEED_LIST:
        ceos.append({"name": c_name, "company": c_company, "ticker": c_ticker,
                      "title": c_title, "net_worth_estimate": float(c_nw)})
        for _ in range(random.randint(12, 22)):
            tr_type = "purchase" if random.random() < 0.25 else "sale"
            shares = random.randint(10, 500) * 1000
            price = round(random.uniform(80, 950), 2)
            tr_date = start_date + timedelta(days=random.randint(0, (today - start_date).days))
            ceo_trades.append({
                "ceo_name": c_name, "company": c_company, "ticker": c_ticker,
                "transaction_type": tr_type, "shares": float(shares),
                "price_per_share": price, "total_value": round(shares * price, 2),
                "trade_date": tr_date, "filing_date": tr_date + timedelta(days=random.randint(1, 4)),
                "is_10b5_1": random.random() < 0.85 if tr_type == "sale" else False,
                "sec_form_4_url": f"https://www.sec.gov/cgi-bin/browse-edgar?action=getcompany&company={c_ticker}&type=4",
            })

    # ── Trump Network ─────────────────────────────────
    trump_members = []
    trump_trades = []
    for m_name, role_cat, title, nw, entity, assets_sum in TRUMP_NETWORK_MEMBERS:
        trump_members.append({"name": m_name, "role_category": role_cat, "title": title,
                               "net_worth_estimate": float(nw), "primary_entity": entity,
                               "key_assets_summary": assets_sum})
    for _ in range(150):
        deal = random.choice(TRUMP_DEAL_TYPES)
        m_name, role_cat, desc, ticker, cat, ttype, low, high, raw = deal
        tr_date = start_date + timedelta(days=random.randint(0, (today - start_date).days))
        trump_trades.append({
            "member_name": m_name, "role_category": role_cat, "asset_name": desc,
            "ticker": ticker, "asset_category": cat, "transaction_type": ttype,
            "amount_low": float(low), "amount_high": float(high), "raw_amount": raw,
            "trade_date": tr_date, "disclosure_date": tr_date + timedelta(days=random.randint(1, 10)),
            "details": "Disclosed under Government Ethics & White House Transition filings."
        })

    # ── Legislation Events ────────────────────────────
    legislation = []
    for le in LEGISLATION_EVENTS:
        legislation.append({
            "bill_name": le[0], "bill_number": le[1], "description": le[2],
            "introduced_date": le[3], "passed_date": le[4], "signed_date": le[5],
            "status": le[6], "affected_sectors": le[7], "affected_tickers": le[8],
            "market_impact": le[9], "impact_magnitude": le[10]
        })

    # ── Fed Policy Events ─────────────────────────────
    fed_events = []
    for fe in FED_POLICY_EVENTS:
        fed_events.append({
            "event_date": fe[0], "event_type": fe[1], "fed_funds_rate": fe[2],
            "rate_change_bps": fe[3], "description": fe[4],
            "market_impact": fe[5], "sp500_reaction_pct": fe[6]
        })

    # ── Geopolitical Events ───────────────────────────
    geo_events = []
    for ge in GEOPOLITICAL_EVENTS:
        geo_events.append({
            "event_date": ge[0], "event_name": ge[1], "region": ge[2],
            "category": ge[3], "description": ge[4], "affected_sectors": ge[5],
            "affected_tickers": ge[6], "market_impact": ge[7], "severity": ge[8]
        })

    # ── Hedge Fund Holdings ───────────────────────────
    hedge_funds = []
    hf_holdings = []
    for hf in HEDGE_FUND_LIST:
        hedge_funds.append({"name": hf[0], "manager": hf[1], "aum": float(hf[2]),
                             "strategy": hf[3], "hq_location": hf[4]})
    for ht in HF_HOLDING_TEMPLATES:
        hf_holdings.append({
            "fund_name": ht[0], "ticker": ht[1], "company_name": ht[2],
            "shares": float(ht[3]), "market_value": float(ht[4]),
            "portfolio_pct": ht[5], "change_type": ht[6], "change_pct": ht[7],
            "quarter": "Q2 2025", "filing_date": "2025-08-14", "sector": ht[8]
        })

    # ── Sovereign Wealth Funds ────────────────────────
    swf_funds = []
    swf_allocs = []
    for sf in SWF_LIST:
        swf_funds.append({"name": sf[0], "country": sf[1], "aum": float(sf[2]),
                           "fund_type": sf[3], "source_of_wealth": sf[4]})
    for sa in SWF_ALLOCATION_TEMPLATES:
        swf_allocs.append({
            "fund_name": sa[0], "asset_class": sa[1], "sector": sa[2],
            "region": sa[3], "allocation_pct": sa[4], "market_value": float(sa[5]),
            "quarter": "Q2 2025", "trend": sa[6], "notable_holdings": sa[7]
        })

    # ── Lobbying Records ──────────────────────────────
    lobbying = []
    for lr in LOBBYING_SEED:
        lobbying.append({
            "client_name": lr[0], "ticker": lr[1], "lobbying_firm": lr[2],
            "sector": lr[3], "amount": float(lr[4]), "year": lr[5],
            "quarter": lr[6], "target_agency": lr[7], "issue_area": lr[8],
            "politician_name": lr[9]
        })

    return {
        "politicians": politicians,
        "committees": COMMITTEE_ASSIGNMENTS,
        "trades": trades,
        "ceos": ceos,
        "ceo_trades": ceo_trades,
        "trump_members": trump_members,
        "trump_trades": trump_trades,
        "legislation": legislation,
        "fed_events": fed_events,
        "geo_events": geo_events,
        "hedge_funds": hedge_funds,
        "hf_holdings": hf_holdings,
        "swf_funds": swf_funds,
        "swf_allocs": swf_allocs,
        "lobbying": lobbying,
    }
