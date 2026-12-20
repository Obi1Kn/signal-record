"""
The engine: pure functions, no network.

For ten well-known Bitcoin signals it finds every episode since 2014 and measures how often price was higher
30, 90, 180 and 365 days later, next to the same share for every day of the same period.

Episode rule, the same for every signal: an episode starts on the first day the condition is true after more than
GAP days without it. A signal that flickers for weeks is counted once. A condition that is already true on the first
day of the data is not counted, because its real start is unknown.
"""
from datetime import date, timedelta
from statistics import median
from typing import Any, Callable, Dict, List, Optional, Tuple

START = date(2014, 1, 1)  # earlier years had a thin market and moves that would dominate every average
GAP = 30
HORIZONS = (30, 90, 180, 365)
FEW = 10  # fewer episodes than this: the page shows a hollow marker
DAY = timedelta(days=1)

# id, side, short description of the condition
SIGNALS: List[Tuple[str, str, str]] = [
    ("rsi30", "low", "RSI(14) closes below 30"),
    ("fear10", "low", "Fear & Greed Index at 10 or lower"),
    ("below_realized", "low", "Price closes below the realized price"),
    ("below_200w", "low", "Price closes below its 200-week (1,400-day) average"),
    ("death_cross", "low", "50-day average below the 200-day average"),
    ("rsi70", "high", "RSI(14) closes above 70"),
    ("greed90", "high", "Fear & Greed Index at 90 or higher"),
    ("mvrv3", "high", "Price above 3 times the realized price (MVRV above 3)"),
    ("mayer24", "high", "Price above 2.4 times its 200-day average (Mayer Multiple above 2.4)"),
    ("golden_cross", "high", "50-day average above the 200-day average"),
]


def rsi(closes: List[float], n: int = 14) -> List[Optional[float]]:
    """Wilder's RSI: the first average is a simple mean of n changes, then (previous * (n - 1) + today) / n."""
    out: List[Optional[float]] = [None] * len(closes)
    g = l = 0.0
    for i in range(1, len(closes)):
        up, dn = max(closes[i] - closes[i - 1], 0.0), max(closes[i - 1] - closes[i], 0.0)
        if i <= n:
            g, l = g + up / n, l + dn / n
            if i < n:
                continue
        else:
            g, l = (g * (n - 1) + up) / n, (l * (n - 1) + dn) / n
        out[i] = 100 - 100 / (1 + g / l) if l else 100.0
    return out


def sma(v: List[float], n: int) -> List[Optional[float]]:
    """Simple moving average; None until n values are available."""
    out: List[Optional[float]] = [None] * len(v)
    s = 0.0
    for i, x in enumerate(v):
        s += x - (v[i - n] if i >= n else 0.0)
        if i >= n - 1:
            out[i] = s / n
    return out


def episodes(state: Dict[date, bool], gap: int = GAP) -> List[date]:
    """First day of each episode (see the rule at the top of this file)."""
    out: List[date] = []
    last: Optional[date] = None
    days = sorted(state)
    for d in days:
        if state[d]:
            if last is None:
                if d != days[0]:
                    out.append(d)
            elif (d - last).days > gap:
                out.append(d)
            last = d
    return out


def share(price: Dict[date, float], days: List[date], h: int) -> Dict[str, Any]:
    """Share of the given days on which price was higher h days later. Days whose horizon has not passed are left out."""
    ch = [price[d + h * DAY] / price[d] - 1 for d in days if d in price and d + h * DAY in price]
    if not ch:
        return {"n": 0, "up": 0, "share": None, "median": None, "worst": None, "best": None}
    up = sum(c > 0 for c in ch)
    return {"n": len(ch), "up": up, "share": round(100 * up / len(ch), 1), "median": round(100 * median(ch), 1),
            "worst": round(100 * min(ch), 1), "best": round(100 * max(ch), 1)}


def build(price: Dict[date, float], realized: Dict[date, float], fear: Dict[date, int], today: date) -> Dict[str, Any]:
    """Pure function of the inputs. Only finished UTC days (before `today`) are used."""
    days = [d for d in sorted(price) if d < today]
    if not days:
        raise ValueError("no price data")
    if any(b - a != DAY for a, b in zip(days, days[1:])):
        raise ValueError("price series has missing days")
    c = [price[d] for d in days]
    P = dict(zip(days, c))
    r, s50, s200, w200 = rsi(c), sma(c, 50), sma(c, 200), sma(c, 1400)
    col: Callable[[List[Optional[float]]], Dict[date, float]] = lambda v: {d: x for d, x in zip(days, v) if x is not None}
    R, S50, S200, W200 = col(r), col(s50), col(s200), col(w200)
    rp = {d: v for d, v in realized.items() if v and d in P}
    ratio_rp = {d: P[d] / v for d, v in rp.items()}
    cross = {d: S50[d] / S200[d] for d in S200}
    series: Dict[str, Tuple[Dict[date, float], Callable[[float], bool]]] = {
        "rsi30": (R, lambda v: v < 30),
        "fear10": (fear, lambda v: v <= 10),
        "below_realized": (ratio_rp, lambda v: v < 1),
        "below_200w": ({d: P[d] / v for d, v in W200.items()}, lambda v: v < 1),
        "death_cross": (cross, lambda v: v < 1),
        "rsi70": (R, lambda v: v > 70),
        "greed90": (fear, lambda v: v >= 90),
        "mvrv3": (ratio_rp, lambda v: v > 3),
        "mayer24": ({d: P[d] / v for d, v in S200.items()}, lambda v: v > 2.4),
        "golden_cross": (cross, lambda v: v > 1),
    }
    out = []
    for sid, side, rule in SIGNALS:
        values, cond = series[sid]
        state = {d: bool(cond(v)) for d, v in values.items() if START <= d < today and d in P}
        if not state:
            continue
        ds, ep = sorted(state), episodes(state)
        last = ds[-1]
        out.append({
            "id": sid, "side": side, "rule": rule, "from": ds[0].isoformat(), "to": last.isoformat(),
            "value": round(values[last], 4), "active": state[last], "days_true": sum(state.values()), "days": len(ds),
            "after": {str(h): share(P, ep, h) for h in HORIZONS},
            "all": {str(h): share(P, ds, h) for h in HORIZONS},
            "episodes": [{"date": d.isoformat(), "price": round(P[d], 2),
                          **{str(h): round(100 * (P[d + h * DAY] / P[d] - 1), 1) if d + h * DAY in P else None
                             for h in HORIZONS}} for d in ep],
        })
    return {"updated": days[-1].isoformat(), "price": round(c[-1], 2), "start": START.isoformat(), "gap": GAP,
            "few": FEW, "horizons": list(HORIZONS), "signals": out}
