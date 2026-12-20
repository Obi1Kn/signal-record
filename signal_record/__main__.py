"""Fetch the data, run the engine, write docs/data/signal-record.json.

    python -m signal_record                 # writes docs/data/signal-record.json
    python -m signal_record --out other.json
"""
import argparse
import json
import sys
from datetime import datetime, timezone
from pathlib import Path

from . import sources
from .engine import SIGNALS, build

ROOT = Path(__file__).resolve().parent.parent
DEFAULT_OUT = ROOT / "docs" / "data" / "signal-record.json"
CREDITS = {
    "price": "Bitview (https://bitview.space), CC BY 4.0 (https://creativecommons.org/licenses/by/4.0/)",
    "realized_price": "Bitview (https://bitview.space), CC BY 4.0",
    "fear_greed": "alternative.me Crypto Fear & Greed Index (https://alternative.me/crypto/fear-and-greed-index/)",
    "calculations": "RSI, averages, episodes and shares computed by this project (MIT)",
}


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(prog="signal_record")
    ap.add_argument("--out", type=Path, default=DEFAULT_OUT)
    a = ap.parse_args(argv)
    now = datetime.now(timezone.utc)
    price = sources.bitview("price_close")
    realized = sources.bitview("realized_price")
    fear = sources.fear_greed()
    data = build(price, realized, fear, now.date())
    if len(data["signals"]) < len(SIGNALS):  # keep the previous file rather than publish a partial one
        print(f"only {len(data['signals'])} signals computed, file not written", file=sys.stderr)
        return 1
    data = {"generated": now.replace(microsecond=0).isoformat(), **data, "credits": CREDITS}
    a.out.parent.mkdir(parents=True, exist_ok=True)
    a.out.write_text(json.dumps(data, separators=(",", ":")) + "\n", encoding="utf-8")
    eps = sum(len(s["episodes"]) for s in data["signals"])
    print(f"wrote {a.out} : {len(data['signals'])} signals, {eps} episodes, data to {data['updated']}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
