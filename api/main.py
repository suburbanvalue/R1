"""
Market Dashboard — FastAPI backend

Serves yfinance price data as JSON for the React web frontend.
Includes a simple in-memory cache (4-minute TTL) so rapid refreshes
don't hammer Yahoo Finance.

Run:
    pip install -r requirements.txt
    uvicorn main:app --port 8000 --reload
"""

from __future__ import annotations

import asyncio
import time
from datetime import datetime
from typing import Optional

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from pathlib import Path
import pandas as pd
import yfinance as yf

app = FastAPI(title="Market Dashboard API", version="1.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["GET"],
    allow_headers=["*"],
)

# ── ETF Universe ──────────────────────────────────────────────────────────────
# Keep in sync with web/src/universe.ts
SECTIONS: list[tuple[str, list[tuple[str, str]]]] = [
    ("US Factors", [
        ("Value",           "VLUE"),
        ("Momentum",        "MTUM"),
        ("Quality",         "QUAL"),
        ("Min Vol",         "USMV"),
        ("Growth",          "VUG"),
        ("Dividend",        "VYM"),
        ("Equal Weight",    "RSP"),
        ("Low Size",        "SIZE"),
    ]),
    ("Europe Factors", [
        ("EAFE Value",      "EFV"),
        ("EAFE Momentum",   "IMTM"),
        ("EAFE Quality",    "IQLT"),
        ("EAFE Min Vol",    "EFAV"),
        ("EAFE Low Vol",    "IDLV"),
        ("Intl Dividend",   "IDV"),
        ("Intl Value",      "IVAL"),
    ]),
    ("Global Factors", [
        ("Min Vol",         "ACWV"),
        ("Multifactor",     "ACWF"),
        ("Value",           "GVAL"),
        ("Momentum",        "GMOM"),
        ("Quality",         "IQLT"),
        ("Shareholder Yld", "SYLD"),
    ]),
    ("US Sectors", [
        ("Technology",      "XLK"),
        ("Cons. Disc.",     "XLY"),
        ("Cons. Staples",   "XLP"),
        ("Energy",          "XLE"),
        ("Financials",      "XLF"),
        ("Health Care",     "XLV"),
        ("Industrials",     "XLI"),
        ("Materials",       "XLB"),
        ("Real Estate",     "XLRE"),
        ("Utilities",       "XLU"),
        ("Comm. Svcs",      "XLC"),
    ]),
    ("Europe Sectors", [
        ("Financials",      "EUFN"),
        ("Technology",      "ESGE"),
        ("Health Care",     "IHF"),
        ("Energy",          "IXC"),
        ("Real Estate",     "IFEU"),
        ("Broad Europe",    "IEUR"),
        ("Eurozone",        "EZU"),
        ("UK",              "EWU"),
        ("Germany",         "EWG"),
    ]),
    ("Global Sectors", [
        ("Technology",      "IXN"),
        ("Health Care",     "IXJ"),
        ("Energy",          "IXC"),
        ("Financials",      "IXG"),
        ("Industrials",     "EXI"),
        ("Materials",       "MXI"),
        ("Cons. Staples",   "KXI"),
        ("Cons. Disc.",     "RXI"),
        ("Telecom",         "IXP"),
    ]),
    ("US Size", [
        ("Large Cap",       "IVV"),
        ("Mid Cap",         "IJH"),
        ("Small Cap",       "IJR"),
        ("Micro Cap",       "IWC"),
    ]),
    ("Europe Size", [
        ("Europe Broad",    "IEUR"),
        ("Eurozone LC",     "EZU"),
        ("Europe SC",       "IEUS"),
        ("Intl SC",         "SCHC"),
    ]),
    ("Global Size", [
        ("All World",       "VT"),
        ("ACWI",            "ACWI"),
        ("ACWI ex-US",      "ACWX"),
        ("Ex-US Small",     "VSS"),
        ("Intl Small",      "SCHC"),
    ]),
]


def _all_tickers() -> list[str]:
    return list({t for _, items in SECTIONS for _, t in items})


def _fetch_returns() -> dict[str, dict]:
    tickers = _all_tickers()
    raw = yf.download(
        tickers,
        period="14mo",
        auto_adjust=True,
        progress=False,
        show_errors=False,
    )
    if raw.empty:
        return {}

    if isinstance(raw.columns, pd.MultiIndex):
        level0 = raw.columns.get_level_values(0).unique().tolist()
        close_label = "Close" if "Close" in level0 else level0[0]
        prices = raw[close_label]
    else:
        prices = raw[["Close"]]
        prices.columns = [tickers[0]]

    ytd_cutoff = pd.Timestamp(datetime.now().year, 1, 1)
    results: dict[str, dict] = {}

    for ticker in prices.columns:
        series = prices[ticker].dropna()
        if series.empty:
            results[ticker] = {}
            continue

        last = float(series.iloc[-1])

        def pct(n: int, s: pd.Series = series, l: float = last) -> Optional[float]:
            if len(s) > n:
                prev = float(s.iloc[-(n + 1)])
                return round((l / prev - 1) * 100, 2) if prev > 0 else None
            return None

        pre_ytd = series[series.index < ytd_cutoff]
        ytd_base = float(pre_ytd.iloc[-1]) if not pre_ytd.empty else None
        ytd = round((last / ytd_base - 1) * 100, 2) if ytd_base else None

        results[str(ticker)] = {
            "price": round(last, 2),
            "1D":    pct(1),
            "1W":    pct(5),
            "1M":    pct(21),
            "3M":    pct(63),
            "YTD":   ytd,
            "1Y":    pct(252),
        }

    return results


# ── Simple in-memory cache ────────────────────────────────────────────────────
_cache: dict = {}
_cache_ts: float = 0.0
CACHE_TTL = 240  # seconds (4 minutes)


@app.get("/api/health")
async def health() -> dict:
    return {"status": "ok"}


@app.get("/api/returns")
async def get_returns() -> dict:
    """Fetch live prices and compute returns. First call takes ~5–10 s."""
    global _cache, _cache_ts
    if _cache and (time.time() - _cache_ts) < CACHE_TTL:
        return _cache

    loop = asyncio.get_event_loop()
    data = await loop.run_in_executor(None, _fetch_returns)

    _cache = {
        "updated_at": datetime.utcnow().isoformat() + "Z",
        "returns": data,
    }
    _cache_ts = time.time()
    return _cache


# ── Serve built React app in production ───────────────────────────────────────
_dist = Path(__file__).parent.parent / "web" / "dist"
if _dist.exists():
    app.mount("/", StaticFiles(directory=str(_dist), html=True), name="static")
