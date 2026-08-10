"""从 SEC Company Facts 生成与现有分析脚本兼容的财务 CSV。

SEC 是财务主数据源；Yahoo chart 仅用于历史价格和最新收盘价。输出列名与
``fetch_market_data.py`` 保持一致，随后可直接运行 ``ratios.py``。

用法:
    python scripts/fetch_sec_data.py --company AAPL --years 8
"""

from __future__ import annotations

import argparse
import json
import sys
from datetime import datetime, timezone

import pandas as pd
import requests

import config

SEC_HEADERS = {
    "User-Agent": "FinanceResearch/1.0 research@example.com",
    "Accept-Encoding": "gzip, deflate",
}

INCOME_TAGS = {
    "Total Revenue": "RevenueFromContractWithCustomerExcludingAssessedTax",
    "Gross Profit": "GrossProfit",
    "Operating Income": "OperatingIncomeLoss",
    "EBIT": "OperatingIncomeLoss",
    "Net Income Common Stockholders": "NetIncomeLoss",
    "Net Income": "NetIncomeLoss",
    "Pretax Income": "IncomeLossFromContinuingOperationsBeforeIncomeTaxesExtraordinaryItemsNoncontrollingInterest",
    "Tax Provision": "IncomeTaxExpenseBenefit",
    "Research And Development": "ResearchAndDevelopmentExpense",
    "Selling General And Administration": "SellingGeneralAndAdministrativeExpense",
    "Diluted Average Shares": "WeightedAverageNumberOfDilutedSharesOutstanding",
    "Diluted EPS": "EarningsPerShareDiluted",
}

CASHFLOW_TAGS = {
    "Operating Cash Flow": "NetCashProvidedByUsedInOperatingActivities",
    "Capital Expenditure": "PaymentsToAcquirePropertyPlantAndEquipment",
    "Stock Based Compensation": "ShareBasedCompensation",
    "Depreciation Amortization Depletion": "DepreciationDepletionAndAmortization",
    "Repurchase Of Capital Stock": "PaymentsForRepurchaseOfCommonStock",
    "Cash Dividends Paid": "PaymentsOfDividends",
}

INSTANT_TAGS = {
    "Total Assets": "Assets",
    "Stockholders Equity": "StockholdersEquity",
    "Cash And Cash Equivalents": "CashAndCashEquivalentsAtCarryingValue",
    "Current Marketable Securities": "MarketableSecuritiesCurrent",
    "Noncurrent Marketable Securities": "MarketableSecuritiesNoncurrent",
    "Current Debt": "LongTermDebtCurrent",
    "Noncurrent Debt": "LongTermDebtNoncurrent",
    "Commercial Paper": "CommercialPaper",
    "Ordinary Shares Number": "CommonStockSharesOutstanding",
    "Accounts Receivable": "AccountsReceivableNetCurrent",
    "Inventory": "InventoryNet",
    "Accounts Payable": "AccountsPayableCurrent",
    "Net PPE": "PropertyPlantAndEquipmentNet",
}


def _get_json(url: str) -> dict:
    response = requests.get(url, headers=SEC_HEADERS, timeout=60)
    response.raise_for_status()
    return response.json()


def _records(facts: dict, tag: str) -> list[dict]:
    item = facts.get("us-gaap", {}).get(tag)
    if not item:
        return []
    units = item.get("units", {})
    preferred = "shares" if "Shares" in tag or tag.endswith("SharesOutstanding") else None
    if tag == "EarningsPerShareDiluted":
        preferred = "USD/shares"
    if preferred not in units:
        preferred = "USD" if "USD" in units else next(iter(units), None)
    return units.get(preferred, []) if preferred else []


def _latest(rows: list[dict]) -> dict | None:
    return max(rows, key=lambda x: (x.get("filed", ""), x.get("accn", "")), default=None)


def _annual_record(facts: dict, tag: str, year: int) -> dict | None:
    rows = [
        x for x in _records(facts, tag)
        if x.get("form") == "10-K" and x.get("fp") == "FY"
        and x.get("frame") == f"CY{year}" and x.get("start")
    ]
    return _latest(rows)


def _annual_series(facts: dict, tag: str, years: list[int]) -> dict[str, float]:
    out = {}
    for year in years:
        row = _annual_record(facts, tag, year)
        if row:
            out[row["end"]] = row["val"]
    return out


def _quarter_series(facts: dict, tag: str, years: list[int]) -> dict[str, float]:
    rows = _records(facts, tag)
    out: dict[str, tuple[str, float]] = {}

    # SEC 的 frame 标记能可靠区分单季值与六/九个月累计值。
    for row in rows:
        if row.get("form") != "10-Q" or not row.get("frame") or not row.get("start"):
            continue
        days = (pd.Timestamp(row["end"]) - pd.Timestamp(row["start"])).days
        if not 75 <= days <= 110:
            continue
        prior = out.get(row["end"])
        candidate = (row.get("filed", ""), row["val"])
        if prior is None or candidate[0] > prior[0]:
            out[row["end"]] = candidate

    # 现金流量表通常只披露六/九个月累计值，按同一财年起点逐季相减。
    by_start: dict[str, dict[str, dict]] = {}
    for row in rows:
        if row.get("form") != "10-Q" or not row.get("start") or not row.get("end"):
            continue
        key = (row["start"], row["end"])
        existing = by_start.setdefault(row["start"], {}).get(row["end"])
        if existing is None or (row.get("filed", ""), row.get("accn", "")) > (
            existing.get("filed", ""), existing.get("accn", "")
        ):
            by_start[row["start"]][row["end"]] = row
    for start, periods in by_start.items():
        ordered = sorted(periods.values(), key=lambda x: x["end"])
        previous = 0.0
        for row in ordered:
            days = (pd.Timestamp(row["end"]) - pd.Timestamp(start)).days
            if days > 300:
                continue
            out[row["end"]] = (row.get("filed", ""), row["val"] - previous)
            previous = row["val"]

    # 10-K 不单列第四季度，按全年减九个月累计值补齐。
    for year in years:
        annual = _annual_record(facts, tag, year)
        if not annual:
            continue
        ytd = [
            x for x in rows
            if x.get("form") == "10-Q" and x.get("start") == annual["start"]
            and x.get("end", "") < annual["end"]
        ]
        if not ytd:
            continue
        ytd_row = max(ytd, key=lambda x: (x.get("end", ""), x.get("filed", "")))
        value = annual["val"] - ytd_row["val"]
        if tag == "WeightedAverageNumberOfDilutedSharesOutstanding":
            value = annual["val"] * 4 - ytd_row["val"] * 3
        out[annual["end"]] = (annual.get("filed", ""), value)

    return {end: value for end, (_, value) in sorted(out.items())}


def _instant_series(facts: dict, tag: str, ends: list[str]) -> dict[str, float]:
    rows = _records(facts, tag)
    out = {}
    for end in ends:
        row = _latest([
            x for x in rows
            if x.get("form") in {"10-K", "10-Q"} and x.get("end") == end
        ])
        if row:
            out[end] = row["val"]
    return out


def _statement(facts: dict, tags: dict[str, str], years: list[int], quarterly: bool) -> pd.DataFrame:
    values = {}
    for column, tag in tags.items():
        values[column] = (
            _quarter_series(facts, tag, years)
            if quarterly else _annual_series(facts, tag, years)
        )
    df = pd.DataFrame(values).sort_index()
    if "Net Income" in df:
        df["Normalized Income"] = df["Net Income"]
        df["Total Unusual Items"] = 0.0
    return df


def _balance(facts: dict, ends: list[str]) -> pd.DataFrame:
    raw = pd.DataFrame({
        column: _instant_series(facts, tag, ends)
        for column, tag in INSTANT_TAGS.items()
    }).sort_index()
    for column in raw.columns:
        raw[column] = pd.to_numeric(raw[column], errors="coerce")
    raw["Total Debt"] = raw[["Current Debt", "Noncurrent Debt", "Commercial Paper"]].sum(axis=1)
    raw["Cash Cash Equivalents And Short Term Investments"] = raw[
        ["Cash And Cash Equivalents", "Current Marketable Securities", "Noncurrent Marketable Securities"]
    ].sum(axis=1)
    raw["Net Debt"] = raw["Total Debt"] - raw["Cash Cash Equivalents And Short Term Investments"]
    return raw


def _prices(ticker: str, years: int) -> tuple[pd.DataFrame, dict]:
    url = f"https://query1.finance.yahoo.com/v8/finance/chart/{ticker}"
    payload = requests.get(
        url,
        params={"range": f"{years}y", "interval": "1d", "events": "div,splits"},
        headers={"User-Agent": "Mozilla/5.0"},
        timeout=60,
    )
    payload.raise_for_status()
    result = payload.json()["chart"]["result"][0]
    quote = result["indicators"]["quote"][0]
    adj = result["indicators"].get("adjclose", [{}])[0].get("adjclose", quote.get("close"))
    df = pd.DataFrame({
        "Open": quote.get("open"),
        "High": quote.get("high"),
        "Low": quote.get("low"),
        "Close": quote.get("close"),
        "Adj Close": adj,
        "Volume": quote.get("volume"),
    }, index=pd.to_datetime(result["timestamp"], unit="s", utc=True).tz_localize(None))
    df.index.name = "date"
    return df.dropna(subset=["Close"]), result["meta"]


def fetch(company: config.Company, years: int) -> None:
    if not company.cik:
        raise SystemExit(f"{company.name} 未配置 SEC CIK")
    company.data_path.mkdir(parents=True, exist_ok=True)
    facts_json = _get_json(f"https://data.sec.gov/api/xbrl/companyfacts/CIK{company.cik}.json")
    facts = facts_json["facts"]
    current_year = datetime.now().year
    fiscal_years = list(range(current_year - years, current_year + 1))

    income_annual = _statement(facts, INCOME_TAGS, fiscal_years, quarterly=False)
    income_quarterly = _statement(facts, INCOME_TAGS, fiscal_years, quarterly=True).tail(16)
    cashflow_annual = _statement(facts, CASHFLOW_TAGS, fiscal_years, quarterly=False)
    cashflow_quarterly = _statement(facts, CASHFLOW_TAGS, fiscal_years, quarterly=True).tail(16)

    annual_ends = income_annual.index.tolist()
    quarter_ends = income_quarterly.index.tolist()
    balance_annual = _balance(facts, annual_ends)
    balance_quarterly = _balance(facts, quarter_ends)

    outputs = {
        "income_annual": income_annual,
        "income_quarterly": income_quarterly,
        "balance_annual": balance_annual,
        "balance_quarterly": balance_quarterly,
        "cashflow_annual": cashflow_annual,
        "cashflow_quarterly": cashflow_quarterly,
    }
    for name, df in outputs.items():
        df.index.name = "date"
        df.to_csv(company.data_path / f"{name}.csv", encoding="utf-8-sig")
        print(f"[ok] {name}: {len(df)} 行")

    prices, market = _prices(company.ticker, years)
    prices.to_csv(company.data_path / "prices_daily.csv", encoding="utf-8-sig")

    latest_income = income_quarterly.tail(4).sum(numeric_only=True)
    latest_cashflow = cashflow_quarterly.tail(4).sum(numeric_only=True)
    latest_balance = balance_quarterly.iloc[-1]
    price = float(market["regularMarketPrice"])
    shares = float(latest_balance["Ordinary Shares Number"])
    market_cap = price * shares
    net_cash = -float(latest_balance["Net Debt"])
    ev = market_cap - net_cash
    revenue = float(latest_income["Total Revenue"])
    op_income = float(latest_income["Operating Income"])
    net_income = float(latest_income["Net Income"])
    da = float(latest_cashflow["Depreciation Amortization Depletion"])
    ocf = float(latest_cashflow["Operating Cash Flow"])
    capex = float(latest_cashflow["Capital Expenditure"])
    ttm_eps = float(income_quarterly.tail(4)["Diluted EPS"].sum())

    profile = {
        "longName": facts_json.get("entityName"),
        "sector": "Technology",
        "industry": "Consumer Electronics",
        "currency": market.get("currency", company.currency),
        "marketCap": market_cap,
        "enterpriseValue": ev,
        "sharesOutstanding": shares,
        "currentPrice": price,
        "fiftyTwoWeekHigh": market.get("fiftyTwoWeekHigh"),
        "fiftyTwoWeekLow": market.get("fiftyTwoWeekLow"),
        "trailingPE": price / ttm_eps,
        "priceToBook": market_cap / float(latest_balance["Stockholders Equity"]),
        "priceToSalesTrailing12Months": market_cap / revenue,
        "enterpriseToRevenue": ev / revenue,
        "enterpriseToEbitda": ev / (op_income + da),
        "trailingEps": ttm_eps,
        "totalRevenue": revenue,
        "grossMargins": float(latest_income["Gross Profit"]) / revenue,
        "operatingMargins": op_income / revenue,
        "profitMargins": net_income / revenue,
        "totalCash": float(latest_balance["Cash Cash Equivalents And Short Term Investments"]),
        "totalDebt": float(latest_balance["Total Debt"]),
        "freeCashflow": ocf - capex,
        "operatingCashflow": ocf,
        "ticker": company.ticker,
        "fetched_at": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "financial_data_source": "SEC Company Facts",
        "price_data_source": "Yahoo chart API",
    }
    (company.data_path / "profile.json").write_text(
        json.dumps(profile, ensure_ascii=False, indent=2), encoding="utf-8"
    )
    print(f"[ok] prices_daily: {len(prices)} 行")
    print(f"[ok] profile: ${price:.2f}，市值 ${market_cap / 1e12:.2f} 万亿")


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--company", required=True)
    ap.add_argument("--years", type=int, default=8)
    args = ap.parse_args()
    fetch(config.get(args.company), args.years)


if __name__ == "__main__":
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    main()
