# CongTracker — Financial Intelligence Platform

A comprehensive, modern financial intelligence platform designed to track US Congress STOCK Act disclosures, corporate CEO insider transactions (SEC Form 4), the Trump inner circle financial network, institutional smart money (Hedge Fund 13Fs & Sovereign Wealth Funds), legislation timelines, Federal Reserve policy decisions, and geopolitical market events.

---

## Key Features & Modules

### 1. Live Congressional Trade Stream
- Real-time periodic transaction reports (PTRs) filed under the STOCK Act.
- Automated **0-100 Suspicion Score Engine** evaluating committee jurisdiction alignment, trade size, STOCK Act disclosure delays (>45 days), and option leverage.
- Options tracking (Call/Put contracts, strike prices, expiry dates).

### 2. Congressional Profiles & Committee Oversight
- Detailed profiles for House and Senate members.
- Committee and subcommittee assignment breakdown with designated sector oversight responsibilities.
- Asset inventories and estimated net worth disclosures under the Ethics in Government Act.

### 3. CEO & Corporate Insiders (SEC Form 4)
- Form 4 transaction tracking for tech founders, billionaire executives, and corporate directors.
- Distinction between 10b5-1 pre-scheduled trading plans and discretionary trades.

### 4. Trump Inner Circle & Executive Network
- Financial transaction tracking across Family, DOGE/Government advisors, and Wall Street allies.
- Monitoring Trump Media (DJT) equity, crypto projects (WLF, Tether custody), commercial real estate, and government tech procurement.

### 5. Smart Money — Hedge Funds & Sovereign Wealth
- **Hedge Fund 13F Holdings**: Portfolio changes, new positions, and total position value across top asset managers (Bridgewater, Citadel, Renaissance, Berkshire Hathaway, ARK Invest).
- **Sovereign Wealth Funds**: Asset class and sector allocations across $8+ Trillion in sovereign assets (Norway GPFG, Saudi PIF, China CIC, Abu Dhabi ADIA, Temasek).

### 6. Macro Context & Global Events
- **Legislation Timeline**: Impact ratings and ticker mappings for major bills (CHIPS Act, Inflation Reduction Act, AI Executive Order, BIOSECURE Act).
- **Fed Policy Tracker**: Federal Reserve rate decisions, basis point changes, interest rate levels, and same-day S&P 500 market reaction percentages.
- **Geopolitical Events**: Wars, tariffs, sanctions, and currency carry trade unwinds categorized by severity (1-10).

### 7. Conflict Detection & Lobbying Correlation
- Automated cross-referencing between corporate lobbying expenditures ($5M–$20M+) and politician trading activity in the same company.
- Flagged suspicion alerts highlighting potential conflicts of interest.

### 8. Analytics & Sector Heatmap
- Interactive charts: Buy vs. Sell order ratio, top traded tickers, chamber distribution, and STOCK Act timeliness compliance.
- **Sector Capital Flow Heatmap**: Net money flow calculations (`total buys - total sells`) per sector.

---

## Tech Stack

- **Backend**: Python 3.14, FastAPI, SQLAlchemy, SQLite, APScheduler, Pydantic
- **Frontend**: Vanilla JavaScript (ES6+), HTML5, Custom CSS with Glassmorphism & Fixed Sidebar, Chart.js
- **Design System**: Dark Terminal Aesthetic, Plus Jakarta Sans, JetBrains Mono

---

## Quick Start

### 1. Install Dependencies

```bash
pip install -r requirements.txt
```

### 2. Launch Application

```bash
# Run from the CongTracker/ directory:
python -m uvicorn backend.main:app --port 8000
```

### 3. Access Dashboard

Open your browser and navigate to:
**`http://localhost:8000`**

- API Documentation: **`http://localhost:8000/docs`**

---

## API Endpoints Overview

| Method | Endpoint | Description |
|--------|----------|-------------|
| `GET` | `/api/stats` | Global aggregate statistics |
| `GET` | `/api/trades` | Paginated congressional trades with filters |
| `GET` | `/api/trades/late-disclosures` | Trades disclosed >45 days post-transaction |
| `GET` | `/api/politicians` | Congressional directory with trade counts |
| `GET` | `/api/politicians/{id}` | Politician profile, assets, committees & trades |
| `GET` | `/api/ceo-trades` | SEC Form 4 insider transactions |
| `GET` | `/api/trump-trades` | Trump inner circle network transactions |
| `GET` | `/api/hedge-funds` | Hedge fund 13F portfolio summaries |
| `GET` | `/api/hedge-funds/{id}/holdings` | Detailed 13F holdings for a specific fund |
| `GET` | `/api/sovereign-funds` | Sovereign wealth fund profiles & allocations |
| `GET` | `/api/events/legislation` | Major legislation events & affected tickers |
| `GET` | `/api/events/fed-policy` | Federal Reserve rate decisions & market reactions |
| `GET` | `/api/events/geopolitical` | Geopolitical market events & severity ratings |
| `GET` | `/api/analytics/sector-flow` | Net capital flow calculations per sector |
| `GET` | `/api/analytics/suspicion-alerts` | High-suspicion trade alerts |
| `GET` | `/api/analytics/lobbying-conflicts` | Lobbying spend ↔ politician trade conflicts |
| `POST` | `/api/refresh` | Trigger background data refresh |

---

## Project Structure

```
CongTracker/
├── backend/
│   ├── main.py              # FastAPI application entry point
│   ├── database.py          # SQLite database connection & setup
│   ├── models.py            # SQLAlchemy ORM schemas
│   ├── scheduler.py         # Background sync scheduler
│   ├── seed_data.py         # Financial dataset generator
│   ├── fetchers/            # External scraper modules
│   ├── parsers/             # Normalization & database ingestion
│   └── routers/             # API route handlers
│       ├── trades.py
│       ├── politicians.py
│       ├── ceo_insiders.py
│       ├── trump_network.py
│       ├── events.py
│       ├── smart_money.py
│       └── stats.py
├── frontend/
│   ├── index.html           # Main dashboard HTML (Sidebar layout)
│   ├── styles.css           # Premium dark terminal CSS
│   └── app.js               # Frontend application logic
├── .gitignore               # Excludes secrets, .env*, .db files
├── requirements.txt
└── README.md
```
