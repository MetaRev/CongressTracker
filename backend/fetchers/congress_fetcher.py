"""
Congress.gov member info fetcher.
Free API — get a key at https://api.data.gov
Set CONGRESS_API_KEY in .env, or leave blank to skip enrichment.
"""
import requests
import os
import logging
from typing import Optional, Dict, Any

logger = logging.getLogger(__name__)

CONGRESS_API_BASE = "https://api.congress.gov/v3"
API_KEY = os.getenv("CONGRESS_API_KEY", "DEMO_KEY")  # DEMO_KEY = 30 req/hour


def get_member_list(limit: int = 250) -> list:
    """Fetch a list of current Congress members."""
    url = f"{CONGRESS_API_BASE}/member"
    params = {"format": "json", "limit": limit, "api_key": API_KEY}
    try:
        resp = requests.get(url, params=params, timeout=15)
        resp.raise_for_status()
        data = resp.json()
        return data.get("members", [])
    except Exception as e:
        logger.warning(f"[Congress API] Could not fetch members: {e}")
        return []


def get_party_emoji(party: Optional[str]) -> str:
    if not party:
        return "🏛️"
    p = party.upper()
    if "D" in p and "R" not in p:
        return "🔵"
    if "R" in p and "D" not in p:
        return "🔴"
    return "⚪"


def build_politician_lookup() -> Dict[str, Dict[str, Any]]:
    """
    Build a name → {party, state, chamber, photo_url} lookup from Congress.gov.
    Falls back to empty dict if API unavailable.
    """
    members = get_member_list()
    lookup = {}
    for m in members:
        name = m.get("name", "")
        # Congress.gov returns "Last, First" format
        if "," in name:
            last, first = name.split(",", 1)
            full_name = f"{first.strip()} {last.strip()}"
        else:
            full_name = name

        terms = m.get("terms", {})
        chamber = "Unknown"
        if isinstance(terms, dict):
            items = terms.get("item", [])
            if items:
                latest = items[-1] if isinstance(items, list) else items
                chamber_raw = latest.get("chamber", "")
                if "House" in chamber_raw:
                    chamber = "House"
                elif "Senate" in chamber_raw:
                    chamber = "Senate"

        party_name = m.get("partyName", "")
        party_abbr = "D" if "Democrat" in party_name else ("R" if "Republican" in party_name else "I")

        lookup[full_name.lower()] = {
            "party": party_abbr,
            "party_name": party_name,
            "state": m.get("state", ""),
            "chamber": chamber,
            "bio_url": m.get("url", ""),
            "photo_url": f"https://bioguide.congress.gov/bioguide/photo/{m.get('bioguideId', 'X')[0]}/{m.get('bioguideId', '')}.jpg",
        }

    logger.info(f"[Congress API] Loaded {len(lookup)} member profiles.")
    return lookup
