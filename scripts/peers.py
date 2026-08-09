"""可比公司倍数表。

相对估值不回答「值多少钱」，只回答「相对同行贵在哪、便宜在哪」。
配合增速与利润率一起看才有意义——单看倍数高低几乎总会得出错误结论。

用法:
    python scripts/peers.py --company NET
    python scripts/peers.py --company NET --extra CRWD ZS PANW
"""

from __future__ import annotations

import argparse
import sys

import pandas as pd
import yfinance as yf

import config

FIELDS = [
    ("公司", lambda i: i.get("shortName")),
    ("市值(十亿)", lambda i: _b(i.get("marketCap"))),
    ("EV/Sales", lambda i: _x(i.get("enterpriseToRevenue"))),
    ("收入增速", lambda i: _p(i.get("revenueGrowth"))),
    ("毛利率", lambda i: _p(i.get("grossMargins"))),
    ("经营利润率", lambda i: _p(i.get("operatingMargins"))),
    ("远期PE", lambda i: _x(i.get("forwardPE"))),
]


def _b(v):
    return f"{v / 1e9:,.1f}" if v else "—"


def _x(v):
    return f"{v:,.1f}" if v else "—"


def _p(v):
    return f"{v:.1%}" if v is not None else "—"


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--company", required=True)
    ap.add_argument("--extra", nargs="*", default=[], help="额外加入对比的代码")
    args = ap.parse_args()

    c = config.get(args.company)
    tickers = [c.ticker] + [t for t in c.peers + args.extra if t != c.ticker]

    rows = []
    for t in tickers:
        try:
            info = yf.Ticker(t).info
        except Exception as e:  # 单只失败不应中断整张表
            print(f"跳过 {t}：{e}", file=sys.stderr)
            continue
        row = {"代码": t}
        row.update({name: fn(info) for name, fn in FIELDS})
        rows.append(row)

    df = pd.DataFrame(rows)
    lines = [
        f"# {c.name} 可比公司倍数", "",
        "由 `scripts/peers.py` 生成，数据来自 yfinance（TTM 口径）。", "",
        df.to_markdown(index=False), "",
        "**读法**：倍数只有配合增速和利润率才有意义。"
        "增速更快、毛利率更高的公司理应享有更高倍数；"
        "如果一家公司倍数最高但增速和毛利率都不是最好的，就需要解释溢价来自什么。", "",
    ]

    out = c.data_path / "peers.md"
    out.write_text("\n".join(lines), encoding="utf-8")
    print("\n".join(lines))
    print(f"已写入 {out}")


if __name__ == "__main__":
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    main()
