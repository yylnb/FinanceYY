"""DCF / 反向 DCF / 敏感性分析。

假设写在 <公司目录>/models/dcf_assumptions.json 里，脚本只负责算，不藏任何隐含假设。
这样做的目的是：模型的价值不在于算出精确数字，而在于逼你把每条假设显式写下来。

用法:
    python scripts/valuation.py --company GOOGL
    python scripts/valuation.py --company GOOGL --price 354.30

自由现金流口径（对股东和债权人的 FCFF）:
    FCFF = EBIT x (1 - 税率) + 折旧摊销 - 资本开支 - 营运资本增加

注意 GAAP 经营利润已包含股权激励费用，因此不再加回 SBC——把 SBC 当成真实成本处理。
"""

from __future__ import annotations

import argparse
import json
import sys
from dataclasses import dataclass

import pandas as pd

import config


@dataclass
class Assumptions:
    base_year: int
    base_revenue: float          # 十亿美元
    growth: list[float]
    op_margin: list[float]
    tax_rate: float
    capex_pct: list[float]       # 占收入比
    da_pct: list[float]          # 占收入比
    wc_pct_of_delta_rev: float
    wacc: float
    terminal_growth: float
    net_cash: float              # 现金及可交易证券 - 有息负债，十亿
    other_assets: float          # 非经营性股权投资（已折价），十亿
    shares: float                # 完全稀释股数，十亿股
    notes: dict

    @classmethod
    def load(cls, path) -> "Assumptions":
        raw = json.loads(path.read_text(encoding="utf-8"))
        n = len(raw["growth"])
        for k in ("op_margin", "capex_pct", "da_pct"):
            if len(raw[k]) != n:
                raise SystemExit(f"假设数组长度不一致：{k} 应为 {n} 项")
        return cls(**raw)


def project(a: Assumptions) -> pd.DataFrame:
    rows = []
    rev = a.base_revenue
    for i, g in enumerate(a.growth):
        prev = rev
        rev = rev * (1 + g)
        ebit = rev * a.op_margin[i]
        nopat = ebit * (1 - a.tax_rate)
        da = rev * a.da_pct[i]
        capex = rev * a.capex_pct[i]
        dwc = (rev - prev) * a.wc_pct_of_delta_rev
        fcff = nopat + da - capex - dwc
        disc = (1 + a.wacc) ** (i + 1)
        rows.append({
            "年份": a.base_year + 1 + i,
            "收入": rev,
            "增速": g,
            "经营利润": ebit,
            "利润率": a.op_margin[i],
            "NOPAT": nopat,
            "折旧摊销": da,
            "资本开支": capex,
            "营运资本增加": dwc,
            "FCFF": fcff,
            "折现因子": 1 / disc,
            "现值": fcff / disc,
        })
    return pd.DataFrame(rows)


def value(a: Assumptions) -> dict:
    df = project(a)
    pv_explicit = df["现值"].sum()

    last = df.iloc[-1]
    tv = last["FCFF"] * (1 + a.terminal_growth) / (a.wacc - a.terminal_growth)
    pv_tv = tv / (1 + a.wacc) ** len(df)

    ev = pv_explicit + pv_tv
    equity = ev + a.net_cash + a.other_assets
    return {
        "df": df,
        "pv_explicit": pv_explicit,
        "terminal_value": tv,
        "pv_terminal": pv_tv,
        "terminal_share": pv_tv / ev,
        "ev": ev,
        "equity": equity,
        "per_share": equity / a.shares,
    }


def reverse_dcf(a: Assumptions, price: float) -> float:
    """在其他假设不变的前提下，求解当前股价隐含的收入增速调整幅度。

    返回值是加在每年增速上的百分点偏移量：正数表示市价隐含比基准更乐观的增长。
    """
    lo, hi = -0.30, 0.30
    for _ in range(200):
        mid = (lo + hi) / 2
        trial = Assumptions(**{**a.__dict__, "growth": [max(g + mid, -0.5) for g in a.growth]})
        if value(trial)["per_share"] < price:
            lo = mid
        else:
            hi = mid
    return (lo + hi) / 2


def sensitivity(a: Assumptions, waccs: list[float], gs: list[float]) -> pd.DataFrame:
    out = pd.DataFrame(index=[f"{w:.1%}" for w in waccs],
                       columns=[f"{g:.1%}" for g in gs], dtype=float)
    for w in waccs:
        for g in gs:
            if w <= g:
                continue
            trial = Assumptions(**{**a.__dict__, "wacc": w, "terminal_growth": g})
            out.loc[f"{w:.1%}", f"{g:.1%}"] = value(trial)["per_share"]
    out.index.name = "WACC \\ 永续增长"
    return out


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--company", required=True)
    ap.add_argument("--price", type=float, help="当前股价，缺省则读 data/profile.json")
    ap.add_argument("--scenario", default="base", help="情景名，对应 models/dcf_<情景>.json")
    args = ap.parse_args()

    c = config.get(args.company)
    path = c.path / "models" / f"dcf_{args.scenario}.json"
    if not path.exists():
        raise SystemExit(f"缺少假设文件 {path}")
    a = Assumptions.load(path)

    price = args.price
    if price is None:
        profile = json.loads((c.data_path / "profile.json").read_text(encoding="utf-8"))
        price = profile.get("currentPrice")

    r = value(a)
    df = r["df"]

    pct = ["增速", "利润率"]
    show = df.copy()
    for col in show.columns:
        if col in pct:
            show[col] = show[col].map(lambda v: f"{v:.1%}")
        elif col == "折现因子":
            show[col] = show[col].map(lambda v: f"{v:.3f}")
        elif col != "年份":
            show[col] = show[col].map(lambda v: f"{v:,.0f}")

    lines = [
        f"# {c.name} 估值模型输出（{args.scenario} 情景）", "",
        f"由 `scripts/valuation.py` 生成，假设见 `models/dcf_{args.scenario}.json`。金额单位：十亿美元。", "",
        "## 假设摘要", "",
        f"- 基准年 {a.base_year}，基准收入 {a.base_revenue:,.1f}",
        f"- WACC {a.wacc:.1%}，永续增长 {a.terminal_growth:.1%}，有效税率 {a.tax_rate:.1%}",
        f"- 净现金 {a.net_cash:,.1f}，非经营性股权资产（已折价）{a.other_assets:,.1f}",
        f"- 完全稀释股数 {a.shares:,.2f} 十亿股",
        "",
    ]
    for k, v in a.notes.items():
        lines.append(f"- **{k}**：{v}")

    lines += ["", "## 现金流预测", "", show.to_markdown(index=False), ""]
    lines += [
        "## 估值结果", "",
        f"| 项目 | 金额 |", "|---|---|",
        f"| 预测期现值合计 | {r['pv_explicit']:,.0f} |",
        f"| 终值 | {r['terminal_value']:,.0f} |",
        f"| 终值现值 | {r['pv_terminal']:,.0f} |",
        f"| 终值占企业价值比重 | {r['terminal_share']:.1%} |",
        f"| 企业价值 EV | {r['ev']:,.0f} |",
        f"| 加：净现金 | {a.net_cash:,.0f} |",
        f"| 加：非经营性股权资产 | {a.other_assets:,.0f} |",
        f"| **股权价值** | **{r['equity']:,.0f}** |",
        f"| **每股价值** | **${r['per_share']:,.0f}** |",
        "",
    ]

    if price:
        upside = r["per_share"] / price - 1
        shift = reverse_dcf(a, price)
        lines += [
            f"当前股价 **${price:,.2f}**，模型价值 **${r['per_share']:,.0f}**，"
            f"隐含空间 **{upside:+.1%}**。", "",
            "## 反向 DCF", "",
            f"在其他假设完全不变的前提下，当前股价对应的收入增速需要比基准情形"
            f"**{'高' if shift > 0 else '低'} {abs(shift):.1%}（每年）**。",
            "",
            f"即市场隐含的十年收入路径约为基准情形每年 "
            f"{', '.join(f'{g + shift:.1%}' for g in a.growth[:5])} …",
            "",
            "反向 DCF 的用法不是算出精确数字，而是判断：这条隐含增长路径，"
            "相对于公司的竞争地位和行业空间，是过于乐观还是过于悲观。", "",
        ]

    sens = sensitivity(a, [a.wacc - 0.02, a.wacc - 0.01, a.wacc, a.wacc + 0.01, a.wacc + 0.02],
                       [a.terminal_growth - 0.01, a.terminal_growth - 0.005,
                        a.terminal_growth, a.terminal_growth + 0.005, a.terminal_growth + 0.01])
    lines += ["## 敏感性：每股价值（美元）", "",
              sens.round(0).to_markdown(), ""]

    out = c.path / "models" / f"valuation_{args.scenario}.md"
    out.write_text("\n".join(lines), encoding="utf-8")
    print("\n".join(lines[-40:]))
    print(f"\n已写入 {out}")


if __name__ == "__main__":
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    main()
