"""抓取公司行情与三大报表，落盘为 CSV。

用法:
    python scripts/fetch_market_data.py --company GOOGL
    python scripts/fetch_market_data.py --company GOOGL --years 15
    python scripts/fetch_market_data.py --all

输出目录: <公司文件夹>/data/
    prices_daily.csv        日线收盘（含成交量）
    income_annual.csv       年度利润表
    income_quarterly.csv    季度利润表
    balance_annual.csv      年度资产负债表
    cashflow_annual.csv     年度现金流量表
    cashflow_quarterly.csv  季度现金流量表
    profile.json            估值快照与公司基本信息
"""

from __future__ import annotations

import argparse
import json
import sys
from datetime import datetime, timezone

import pandas as pd
import yfinance as yf

import config

# yfinance 的报表以列为日期，转置成「行=日期」更符合 Excel 使用习惯
STATEMENTS = {
    "income_annual": ("income_stmt", False),
    "income_quarterly": ("quarterly_income_stmt", False),
    "balance_annual": ("balance_sheet", False),
    "balance_quarterly": ("quarterly_balance_sheet", False),
    "cashflow_annual": ("cash_flow", False),
    "cashflow_quarterly": ("quarterly_cash_flow", False),
}

PROFILE_FIELDS = [
    "longName", "sector", "industry", "fullTimeEmployees", "currency",
    "marketCap", "enterpriseValue", "sharesOutstanding", "floatShares",
    "currentPrice", "fiftyTwoWeekHigh", "fiftyTwoWeekLow",
    "trailingPE", "forwardPE", "priceToBook", "priceToSalesTrailing12Months",
    "enterpriseToRevenue", "enterpriseToEbitda",
    "trailingEps", "forwardEps", "pegRatio",
    "totalRevenue", "grossMargins", "operatingMargins", "profitMargins",
    "returnOnEquity", "returnOnAssets",
    "totalCash", "totalDebt", "debtToEquity", "freeCashflow", "operatingCashflow",
    "revenueGrowth", "earningsGrowth", "beta",
    "dividendYield", "payoutRatio",
]


def _save(df: pd.DataFrame | None, path, label: str) -> None:
    if df is None or len(df) == 0:
        print(f"  [skip] {label}: 无数据")
        return
    out = df.T if label != "prices_daily" else df
    out.index.name = "date"
    out.sort_index(inplace=True)
    out.to_csv(path, encoding="utf-8-sig")
    print(f"  [ok]   {label}: {out.shape[0]} 行 x {out.shape[1]} 列 -> {path.name}")


def fetch(company: config.Company, years: int) -> None:
    print(f"\n=== {company.name} ({company.ticker}) ===")
    company.data_path.mkdir(parents=True, exist_ok=True)
    tk = yf.Ticker(company.ticker)

    hist = tk.history(period=f"{years}y", auto_adjust=False)
    if len(hist):
        hist = hist[["Open", "High", "Low", "Close", "Adj Close", "Volume"]] \
            if "Adj Close" in hist.columns else hist
        hist.index = hist.index.tz_localize(None)
    _save(hist, company.data_path / "prices_daily.csv", "prices_daily")

    for label, (attr, _) in STATEMENTS.items():
        try:
            df = getattr(tk, attr)
        except Exception as exc:                      # yfinance 偶发接口变动
            print(f"  [warn] {label}: {exc}")
            continue
        _save(df, company.data_path / f"{label}.csv", label)

    try:
        info = tk.info or {}
    except Exception as exc:
        print(f"  [warn] profile: {exc}")
        info = {}

    profile = {k: info.get(k) for k in PROFILE_FIELDS}
    profile["ticker"] = company.ticker
    profile["fetched_at"] = datetime.now(timezone.utc).isoformat(timespec="seconds")
    (company.data_path / "profile.json").write_text(
        json.dumps(profile, ensure_ascii=False, indent=2), encoding="utf-8"
    )
    print(f"  [ok]   profile.json（市值 {profile.get('marketCap')}）")


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--company", help=f"公司代号：{', '.join(config.COMPANIES)}")
    ap.add_argument("--all", action="store_true", help="抓取全部公司")
    ap.add_argument("--years", type=int, default=10, help="行情回溯年数，默认 10")
    args = ap.parse_args()

    if args.all:
        targets = list(config.COMPANIES.values())
    elif args.company:
        targets = [config.get(args.company)]
    else:
        ap.error("请指定 --company 或 --all")

    for c in targets:
        fetch(c, args.years)


if __name__ == "__main__":
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    main()
