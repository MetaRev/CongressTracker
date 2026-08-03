"""
Senate Stock Watcher fetcher
Sources:
1. https://senatestockwatcher.com/api
2. Fallback: https://senate-stock-watcher-data.s3-us-west-2.amazonaws.com/data/all_transactions.json
"""
import requests
import logging
from datetime import datetime
from typing import List, Dict, Any

logger = logging.getLogger(__name__)

SENATE_API_URLS = [
    "https://senatestockwatcher.com/api",
    "https://senate-stock-watcher-data.s3-us-west-2.amazonaws.com/data/all_transactions.json",
]

HEADERS = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
    "Accept": "application/json",
}


def _parse_amount(amount_str: str):
    if not amount_str:
        return None, None
    mapping = {
        "$1,001 - $15,000": (1001, 15000),
        "$15,001 - $50,000": (15001, 50000),
        "$50,001 - $100,000": (50001, 100000),
        "$100,001 - $250,000": (100001, 250000),
        "$250,001 - $500,000": (250001, 500000),
        "$500,001 - $1,000,000": (500001, 1000000),
        "$1,000,001 - $5,000,000": (1000001, 5000000),
        "$5,000,001 - $25,000,000": (5000001, 25000000),
        "$25,000,001 - $50,000,000": (25000001, 50000000),
        "Over $50,000,000": (50000001, None),
    }
    for key, (low, high) in mapping.items():
        if key.lower() in str(amount_str).lower():
            return float(low), float(high) if high else None
    import re
    nums = re.findall(r"[\d,]+", str(amount_str).replace("$", ""))
    nums = [float(n.replace(",", "")) for n in nums if n.replace(",", "").isdigit()]
    if len(nums) >= 2:
        return nums[0], nums[1]
    if len(nums) == 1:
        return nums[0], nums[0]
    return None, None


def _parse_date(date_str: str):
    if not date_str or str(date_str).strip() in ("--", "N/A", ""):
        return None
    for fmt in ("%m/%d/%Y", "%Y-%m-%d", "%d/%m/%Y", "%m-%d-%Y"):
        try:
            return datetime.strptime(str(date_str).strip(), fmt).date()
        except ValueError:
            continue
    return None


def fetch_senate_trades() -> List[Dict[str, Any]]:
    """Fetch all Senate PTR trades from primary API or fallback S3 source."""
    data = None
    for url in SENATE_API_URLS:
        try:
            logger.info(f"[Senate Fetcher] Trying {url}...")
            resp = requests.get(url, headers=HEADERS, timeout=15)
            resp.raise_for_status()
            data = resp.json()
            logger.info(f"[Senate Fetcher] Successfully fetched from {url}")
            break
        except Exception as e:
            logger.warning(f"[Senate Fetcher] Failed fetching from {url}: {e}")
            continue

    if not data:
        logger.error("[Senate Fetcher] All sources failed.")
        return []

    trades = []
    for item in data:
        try:
            amount_low, amount_high = _parse_amount(item.get("amount", ""))
            trade_date = _parse_date(item.get("transaction_date", ""))
            disclosure_date = _parse_date(item.get("disclosure_date", ""))

            days_to_disclose = None
            if trade_date and disclosure_date:
                delta = (disclosure_date - trade_date).days
                days_to_disclose = max(0, delta)

            ticker = str(item.get("ticker", "")).strip()
            if ticker in ("--", "N/A", "", "None"):
                ticker = None

            senator_name = item.get("senator", item.get("name", item.get("representative", "Unknown"))).strip()

            trades.append({
                "politician_name": senator_name,
                "chamber": "Senate",
                "ticker": ticker,
                "asset_description": item.get("asset_description", item.get("asset", "")),
                "asset_type": item.get("asset_type", "Stock"),
                "transaction_type": item.get("type", "").lower(),
                "amount_low": amount_low,
                "amount_high": amount_high,
                "raw_amount": item.get("amount", ""),
                "trade_date": trade_date,
                "disclosure_date": disclosure_date,
                "days_to_disclose": days_to_disclose,
                "source_url": item.get("link", item.get("ptr_link", "")),
            })
        except Exception as e:
            continue

    logger.info(f"[Senate Fetcher] Parsed {len(trades)} trades.")
    return trades
