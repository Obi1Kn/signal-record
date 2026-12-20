"""
Data sources. Only two, both allowed for public and commercial reuse with credit:

  Bitview (https://bitview.space), CC BY 4.0: daily close and realized price.
  alternative.me Crypto Fear & Greed Index (https://alternative.me/crypto/fear-and-greed-index/): attribution
  required next to the data.

Standard library only. Three HTTP requests per run.
"""
import json
import urllib.parse
import urllib.request
from datetime import date, datetime, timedelta, timezone
from typing import Dict

BITVIEW = "https://bitview.space/api/series/{}/day1"
FNG = "https://api.alternative.me/fng/?limit=0&format=json"
GENESIS = date(2009, 1, 1)  # Bitview day1 index 0
FETCH_FROM = date(2010, 8, 1)  # the 200-week average needs 1,400 days of history before 2014
UA = {"User-Agent": "signal-record/1.0"}


def _get(url: str) -> dict:
    req = urllib.request.Request(url, headers=UA)
    with urllib.request.urlopen(req, timeout=60) as r:
        return json.loads(r.read().decode("utf-8"))


def bitview(name: str, start: date = FETCH_FROM) -> Dict[date, float]:
    """One Bitview daily series as {date: value}, None values dropped."""
    idx = (start - GENESIS).days
    d = _get(BITVIEW.format(urllib.parse.quote(name)) + "?" + urllib.parse.urlencode({"start": idx}))
    return {GENESIS + timedelta(days=d["start"] + i): float(v) for i, v in enumerate(d["data"]) if v is not None}


def fear_greed() -> Dict[date, int]:
    """The whole Fear & Greed history as {UTC date: value}."""
    rows = _get(FNG)["data"]
    return {datetime.fromtimestamp(int(x["timestamp"]), timezone.utc).date(): int(x["value"]) for x in rows}
