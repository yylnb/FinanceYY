"""把三大报表换算成统一口径的关键指标，输出 CSV + Markdown 表。

用法:
    python scripts/ratios.py --company GOOGL

口径定义见 docs/01_财务指标词典.md。所有公司走同一套计算，保证横向可比。
"""

from __future__ import annotations

import argparse
import sys

import numpy as np
import pandas as pd

import config

BILLION = 1e9


def load(company: config.Company, name: str) -> pd.DataFrame:
    path = company.data_path / f"{name}.csv"
    if not path.exists():
        raise SystemExit(f"缺少 {path}，请先运行 fetch_market_data.py")
    df = pd.read_csv(path, index_col=0)
    df.index = pd.to_datetime(df.index)
    return df.sort_index()


def col(df: pd.DataFrame, *names: str) -> pd.Series:
    """按优先级取列；都不存在则返回全 NaN，避免因字段改名整个脚本崩掉。"""
    for n in names:
        if n in df.columns:
            return pd.to_numeric(df[n], errors="coerce")
    return pd.Series(np.nan, index=df.index)


def build(company: config.Company) -> pd.DataFrame:
    inc = load(company, "income_annual")
    bal = load(company, "balance_annual")
    cfs = load(company, "cashflow_annual")

    years = inc.index
    m = pd.DataFrame(index=years)

    revenue = col(inc, "Total Revenue")
    gross = col(inc, "Gross Profit")
    opinc = col(inc, "Operating Income", "Total Operating Income As Reported")
    ebit = col(inc, "EBIT")
    net = col(inc, "Net Income Common Stockholders", "Net Income")
    pretax = col(inc, "Pretax Income")
    tax = col(inc, "Tax Provision")
    rnd = col(inc, "Research And Development")
    unusual = col(inc, "Total Unusual Items")
    normalized = col(inc, "Normalized Income")

    ocf = col(cfs, "Operating Cash Flow").reindex(years)
    capex = col(cfs, "Capital Expenditure").reindex(years).abs()
    sbc = col(cfs, "Stock Based Compensation").reindex(years)
    dep = col(cfs, "Depreciation Amortization Depletion",
              "Depreciation And Amortization").reindex(years)
    buyback = col(cfs, "Repurchase Of Capital Stock").reindex(years).abs()
    dividend = col(cfs, "Cash Dividends Paid").reindex(years).abs()

    equity = col(bal, "Stockholders Equity", "Common Stock Equity").reindex(years)
    assets = col(bal, "Total Assets").reindex(years)
    debt = col(bal, "Total Debt").reindex(years)
    netdebt = col(bal, "Net Debt").reindex(years)
    cash = col(bal, "Cash Cash Equivalents And Short Term Investments").reindex(years)
    shares = col(bal, "Ordinary Shares Number").reindex(years)
    diluted = col(inc, "Diluted Average Shares")

    reported_tax_rate = tax / pretax
    # A loss year can have a negative reported effective tax rate. Keep that
    # disclosure intact, but normalize the rate used in the NOPAT estimate.
    nopat_tax_rate = reported_tax_rate.clip(0, 0.5)
    nopat = ebit * (1 - nopat_tax_rate)
    invested = (equity + debt - cash).replace(0, np.nan)
    fcf = ocf - capex

    m["营业收入(十亿)"] = revenue / BILLION
    m["收入增速"] = revenue.pct_change()
    m["毛利率"] = gross / revenue
    m["经营利润率"] = opinc / revenue
    m["净利率"] = net / revenue
    m["研发费用率"] = rnd / revenue
    m["净利润(十亿)"] = net / BILLION
    m["扣非净利润(十亿)"] = normalized / BILLION
    m["非经常性损益(十亿)"] = unusual / BILLION
    m["有效税率"] = reported_tax_rate
    m["经营现金流(十亿)"] = ocf / BILLION
    m["资本开支(十亿)"] = capex / BILLION
    m["资本开支/收入"] = capex / revenue
    m["自由现金流(十亿)"] = fcf / BILLION
    m["FCF利润率"] = fcf / revenue
    m["折旧摊销(十亿)"] = dep / BILLION
    m["股权激励(十亿)"] = sbc / BILLION
    m["SBC/收入"] = sbc / revenue
    m["回购(十亿)"] = buyback / BILLION
    m["分红(十亿)"] = dividend / BILLION
    m["股东回报/FCF"] = (buyback + dividend) / fcf
    m["ROE"] = net / equity
    m["ROA"] = net / assets
    m["ROIC"] = nopat / invested
    m["总资产(十亿)"] = assets / BILLION
    m["股东权益(十亿)"] = equity / BILLION
    m["总有息负债(十亿)"] = debt / BILLION
    m["净现金(十亿)"] = -netdebt / BILLION
    m["在外股数(亿股)"] = shares / 1e8
    m["稀释股数(亿股)"] = diluted / 1e8
    m["股数变动"] = shares.pct_change()

    m.index = m.index.strftime("%Y")
    return m.T


def ttm(company: config.Company) -> pd.Series:
    """用最近四个季度合成 TTM，避免只看年报而滞后半年。"""
    inc = load(company, "income_quarterly")
    cfs = load(company, "cashflow_quarterly")
    out: dict[str, float] = {}
    if len(inc) >= 4:
        q = inc.tail(4)
        rev = col(q, "Total Revenue").sum()
        out["TTM 收入(十亿)"] = rev / BILLION
        out["TTM 经营利润率"] = col(q, "Operating Income").sum() / rev
        out["TTM 净利润(十亿)"] = col(q, "Net Income Common Stockholders").sum() / BILLION
        out["TTM 扣非净利润(十亿)"] = col(q, "Normalized Income").sum() / BILLION
        out["TTM 期间"] = f"{q.index[0]:%Y-%m} ~ {q.index[-1]:%Y-%m}"
    if len(cfs) >= 4:
        q = cfs.tail(4)
        o = col(q, "Operating Cash Flow").sum()
        c = col(q, "Capital Expenditure").abs().sum()
        out["TTM 经营现金流(十亿)"] = o / BILLION
        out["TTM 资本开支(十亿)"] = c / BILLION
        out["TTM 自由现金流(十亿)"] = (o - c) / BILLION
        out["TTM 股权激励(十亿)"] = col(q, "Stock Based Compensation").sum() / BILLION
    return pd.Series(out)


def fmt(v, key: str) -> str:
    if pd.isna(v):
        return "—"
    if any(k in key for k in ("率", "增速", "ROE", "ROA", "ROIC", "变动", "/收入", "/FCF")):
        return f"{v * 100:.1f}%"
    return f"{v:,.1f}"


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--company", required=True)
    args = ap.parse_args()
    c = config.get(args.company)

    table = build(c)
    table.to_csv(c.data_path / "financial_summary.csv", encoding="utf-8-sig")

    lines = [
        f"# {c.name} 关键财务指标",
        "",
        "数据来源：yfinance 聚合报表，单位见行名。该表用于统一快速比较，不替代公司监管申报；季度日期可能被标准化为月末。生成脚本 `scripts/ratios.py`。",
        "",
        "ROE、ROA 和 ROIC 使用期末资产负债表余额；有效税率保留报告值，NOPAT 计算另将税率限制在 0%-50%。",
        "",
    ]
    header = "| 指标 | " + " | ".join(table.columns) + " |"
    lines += [header, "|" + "---|" * (len(table.columns) + 1)]
    for key, row in table.iterrows():
        lines.append("| " + key + " | " + " | ".join(fmt(v, key) for v in row) + " |")

    t = ttm(c)
    if len(t):
        lines += ["", "## TTM（最近四个季度滚动）", ""]
        for k, v in t.items():
            lines.append(f"- {k}: {v if isinstance(v, str) else fmt(v, k)}")

    out = c.data_path / "financial_summary.md"
    out.write_text("\n".join(lines), encoding="utf-8")
    print(table.to_string())
    print("\n", t.to_string())
    print(f"\n已写入 {out}")


if __name__ == "__main__":
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    main()
