#!/usr/bin/env python3
"""
Market Dashboard — Terminal ETF Performance Tracker

Tracks factor premia, sector returns, and size effects across
US, Europe, and Global markets using free data from Yahoo Finance.

All tickers are US-listed (USD) to ensure reliable yfinance data.
UCITS / .L / .DE tickers are intentionally avoided — Yahoo Finance
has incomplete and often stale coverage for European-listed ETFs.

Usage:
    python dashboard.py              # one-shot snapshot
    python dashboard.py --watch 300  # auto-refresh every 5 minutes
    python dashboard.py --no-clear   # don't clear screen between refreshes
"""

import sys
import argparse
import time
from datetime import datetime
from typing import Optional

try:
    import yfinance as yf
    import pandas as pd
except ImportError:
    print("Missing dependency. Run:  pip install yfinance pandas rich")
    sys.exit(1)

try:
    from rich.console import Console
    from rich.table import Table
    from rich.columns import Columns
    from rich.text import Text
    from rich import box
    from rich.rule import Rule
except ImportError:
    print("Missing dependency. Run:  pip install yfinance pandas rich")
    sys.exit(1)

console = Console()

# ─── ETF Universe ─────────────────────────────────────────────────────────────
#
# All tickers are US-listed (USD) to guarantee yfinance reliability.
#
# "Europe Factors" uses MSCI EAFE-based ETFs — the closest liquid proxies
# available on US exchanges; EAFE is ~60% Europe, ~25% Japan, ~15% other DM.
#
# "Europe Sectors" uses iShares MSCI Europe sector ETFs listed in the US.
# Coverage is narrower than the full STOXX 600 universe but data is reliable.
#
# "Europe Size" uses the deepest US-listed Europe-specific ETFs available.
# There is no liquid US-listed Europe mid-cap ETF; that row is omitted.

SECTIONS = [

    # ── US Factors ────────────────────────────────────────────────────────────
    ("US Factors", [
        ("Value",           "VLUE"),   # iShares MSCI USA Value Factor
        ("Momentum",        "MTUM"),   # iShares MSCI USA Momentum Factor
        ("Quality",         "QUAL"),   # iShares MSCI USA Quality Factor
        ("Min Vol",         "USMV"),   # iShares MSCI USA Min Volatility
        ("Growth",          "VUG"),    # Vanguard Growth
        ("Dividend",        "VYM"),    # Vanguard High Dividend Yield
        ("Equal Weight",    "RSP"),    # Invesco S&P 500 Equal Weight
        ("Low Size",        "SIZE"),   # iShares MSCI USA Size Factor
    ]),

    # ── Europe / Intl DM Factors ──────────────────────────────────────────────
    # All US-listed, USD. EAFE = Europe + Australasia + Far East.
    ("Europe Factors", [
        ("EAFE Value",      "EFV"),    # iShares MSCI EAFE Value
        ("EAFE Momentum",   "IMTM"),   # iShares MSCI Intl Momentum Factor
        ("EAFE Quality",    "IQLT"),   # iShares MSCI Intl Quality Factor
        ("EAFE Min Vol",    "EFAV"),   # iShares MSCI EAFE Min Volatility
        ("EAFE Low Vol",    "IDLV"),   # Invesco S&P Intl Developed Low Vol
        ("Intl Dividend",   "IDV"),    # iShares Intl Select Dividend
        ("Intl Value",      "IVAL"),   # Alpha Architect Intl Quantitative Value
    ]),

    # ── Global Factors ────────────────────────────────────────────────────────
    ("Global Factors", [
        ("Min Vol",         "ACWV"),   # iShares MSCI ACWI Min Volatility
        ("Multifactor",     "ACWF"),   # iShares MSCI Global Multifactor
        ("Value",           "GVAL"),   # Cambria Global Value
        ("Momentum",        "GMOM"),   # Cambria Global Momentum
        ("Quality",         "IQLT"),   # iShares MSCI Intl Quality Factor
        ("Shareholder Yld", "SYLD"),   # Cambria Shareholder Yield
    ]),

    # ── US Sectors ────────────────────────────────────────────────────────────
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

    # ── Europe Sectors ────────────────────────────────────────────────────────
    # iShares MSCI Europe sector ETFs — US-listed, USD
    # Note: narrower coverage than STOXX 600; no separate Autos/Resources ETF.
    ("Europe Sectors", [
        ("Financials",      "EUFN"),   # iShares MSCI Europe Financials
        ("Technology",      "ESGE"),   # iShares MSCI Europe ESG (tech-heavy; best available proxy)
        ("Health Care",     "IHF"),    # iShares Global Health Care (EU-tilted)
        ("Energy",          "IXC"),    # iShares Global Energy (broad; best proxy)
        ("Real Estate",     "IFEU"),   # iShares Europe Developed Real Estate
        ("Broad Europe",    "IEUR"),   # iShares Core MSCI Europe (benchmark)
        ("Eurozone",        "EZU"),    # iShares MSCI Eurozone
        ("UK",              "EWU"),    # iShares MSCI United Kingdom
        ("Germany",         "EWG"),    # iShares MSCI Germany
    ]),

    # ── Global Sectors ────────────────────────────────────────────────────────
    # iShares Global sector ETFs — US-listed, USD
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

    # ── US Size ───────────────────────────────────────────────────────────────
    ("US Size", [
        ("Large Cap",       "IVV"),    # iShares Core S&P 500
        ("Mid Cap",         "IJH"),    # iShares Core S&P Mid-Cap
        ("Small Cap",       "IJR"),    # iShares Core S&P Small-Cap
        ("Micro Cap",       "IWC"),    # iShares Micro-Cap ETF
    ]),

    # ── Europe Size ───────────────────────────────────────────────────────────
    # US-listed only; no liquid US-listed Europe mid-cap ETF exists.
    ("Europe Size", [
        ("Europe Broad",    "IEUR"),   # iShares Core MSCI Europe
        ("Eurozone LC",     "EZU"),    # iShares MSCI Eurozone
        ("Europe SC",       "IEUS"),   # iShares MSCI Europe Small-Cap
        ("Intl SC",         "SCHC"),   # Schwab Intl Small-Cap (DM proxy)
    ]),

    # ── Global Size ───────────────────────────────────────────────────────────
    ("Global Size", [
        ("All World",       "VT"),     # Vanguard Total World Stock
        ("ACWI",            "ACWI"),   # iShares MSCI ACWI
        ("ACWI ex-US",      "ACWX"),   # iShares MSCI ACWI ex US
        ("Ex-US Small",     "VSS"),    # Vanguard FTSE All-World ex-US SC
        ("Intl Small",      "SCHC"),   # Schwab Intl Small-Cap
    ]),
]

# Layout: three groups of three sections each
GROUPS = [
    ("FACTORS",  SECTIONS[0:3]),
    ("SECTORS",  SECTIONS[3:6]),
    ("SIZE",     SECTIONS[6:9]),
]

# ─── Data Fetching ────────────────────────────────────────────────────────────

def all_tickers() -> list[str]:
    """Return deduplicated list of all tickers in the universe."""
    return list({t for _, items in SECTIONS for _, t in items})


def fetch_prices(tickers: list[str]) -> pd.DataFrame:
    """Download ~14 months of adjusted close prices for all tickers at once."""
    console.print("[dim]Fetching market data …[/dim]", end="\r")

    raw = yf.download(
        tickers,
        period="14mo",
        auto_adjust=True,
        progress=False,
        show_errors=False,
    )

    console.print(" " * 50, end="\r")  # clear status line

    if raw.empty:
        return pd.DataFrame(columns=tickers)

    # yfinance returns MultiIndex columns for multi-ticker downloads
    if isinstance(raw.columns, pd.MultiIndex):
        # Newer yfinance: ("Price", "Ticker") levels
        # Older yfinance: ("field", "ticker") levels
        level0 = raw.columns.get_level_values(0).unique().tolist()
        close_label = "Close" if "Close" in level0 else level0[0]
        close = raw[close_label]
    else:
        # Single ticker — flat columns
        close = raw[["Close"]]
        close.columns = [tickers[0]]

    return close


def calc_returns(prices: pd.DataFrame) -> dict[str, dict]:
    """Compute return metrics for every ticker."""
    results: dict[str, dict] = {}

    ytd_cutoff = pd.Timestamp(datetime.now().year, 1, 1)

    for ticker in prices.columns:
        series = prices[ticker].dropna()

        if series.empty:
            results[ticker] = {}
            continue

        last = float(series.iloc[-1])

        def pct(n_bdays: int) -> Optional[float]:
            if len(series) > n_bdays:
                prev = float(series.iloc[-(n_bdays + 1)])
                return (last / prev - 1) * 100 if prev > 0 else None
            return None

        # YTD: compare last price to last close of the previous year
        pre_ytd = series[series.index < ytd_cutoff]
        ytd_base = float(pre_ytd.iloc[-1]) if not pre_ytd.empty else None
        ytd: Optional[float] = ((last / ytd_base - 1) * 100) if ytd_base else None

        results[ticker] = {
            "price": last,
            "1D":    pct(1),
            "1W":    pct(5),
            "1M":    pct(21),
            "3M":    pct(63),
            "YTD":   ytd,
            "1Y":    pct(252),
        }

    return results


# ─── Formatting ───────────────────────────────────────────────────────────────

PERF_COLS = ["1D", "1W", "1M", "3M", "YTD", "1Y"]


def _pct_text(val: Optional[float]) -> Text:
    if val is None:
        return Text("  N/A", style="dim", justify="right")
    sign = "+" if val >= 0 else ""
    if val >= 2.0:
        style = "bold bright_green"
    elif val >= 0:
        style = "green"
    elif val > -2.0:
        style = "red"
    else:
        style = "bold bright_red"
    return Text(f"{sign}{val:5.1f}%", style=style, justify="right")


def _price_str(val: Optional[float], ticker: str) -> str:
    if val is None:
        return "N/A"
    if ticker.endswith(".DE"):
        return f"€{val:8.2f}"
    if ticker.endswith(".L"):
        return f"£{val:8.2f}"
    return f"${val:8.2f}"


def build_table(title: str, items: list[tuple[str, str]], returns: dict) -> Table:
    t = Table(
        title=f"[bold white]{title}[/bold white]",
        title_justify="left",
        box=box.MINIMAL_HEAVY_HEAD,
        show_header=True,
        header_style="bold dim",
        expand=False,
        padding=(0, 1),
    )

    t.add_column("Name",   style="white",        min_width=16, no_wrap=True)
    t.add_column("Ticker", style="bright_black",  min_width=8,  no_wrap=True)
    t.add_column("Price",  justify="right",       min_width=10)
    for col in PERF_COLS:
        t.add_column(col,  justify="right",       min_width=7)

    for name, ticker in items:
        r = returns.get(ticker, {})
        price = _price_str(r.get("price"), ticker) if r else "N/A"
        t.add_row(
            name,
            ticker,
            price,
            *[_pct_text(r.get(c)) for c in PERF_COLS],
        )

    return t


# ─── Rendering ────────────────────────────────────────────────────────────────

def render(returns: dict, watch: bool = False) -> None:
    ts = datetime.now().strftime("%Y-%m-%d  %H:%M:%S")

    console.print()
    console.print(
        Rule(f"[bold cyan]  MARKET DASHBOARD[/bold cyan]  [dim]{ts}[/dim]  ")
    )
    console.print()

    for group_label, sections in GROUPS:
        console.print(f"[bold yellow]── {group_label} [/bold yellow]")
        tables = [build_table(name, items, returns) for name, items in sections]
        console.print(Columns(tables, equal=False, expand=False, padding=(0, 2)))
        console.print()

    footer = "Yahoo Finance via yfinance · prices may be delayed 15 min"
    if watch:
        footer += " · Ctrl+C to quit"
    console.print(Rule(f"[dim]{footer}[/dim]"))


# ─── Entry Point ──────────────────────────────────────────────────────────────

def main() -> None:
    parser = argparse.ArgumentParser(
        description="Terminal ETF factor / sector / size dashboard",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog=__doc__,
    )
    parser.add_argument(
        "--watch", "-w",
        type=int, metavar="SECS", default=None,
        help="Auto-refresh interval in seconds (e.g. 300)",
    )
    parser.add_argument(
        "--no-clear",
        action="store_true",
        help="Do not clear the screen before each render",
    )
    args = parser.parse_args()

    tickers = all_tickers()

    def run_once() -> None:
        try:
            prices  = fetch_prices(tickers)
            returns = calc_returns(prices)
        except Exception as exc:
            console.print(f"\n[red]Error fetching data:[/red] {exc}\n")
            return
        if not args.no_clear:
            console.clear()
        render(returns, watch=bool(args.watch))

    run_once()

    if args.watch:
        try:
            while True:
                time.sleep(args.watch)
                run_once()
        except KeyboardInterrupt:
            console.print("\n[dim]Dashboard stopped.[/dim]\n")


if __name__ == "__main__":
    main()
