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
        # 亏损年份不产生现金税盾，直接取 EBIT，避免高估亏损期的现金流
        nopat = ebit * (1 - a.tax_rate) if ebit > 0 else ebit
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


def shift_growth(a: Assumptions, shift: float) -> Assumptions:
    return Assumptions(**{**a.__dict__, "growth": [max(g + shift, -0.5) for g in a.growth]})


def shift_margin(a: Assumptions, shift: float) -> Assumptions:
    return Assumptions(**{**a.__dict__, "op_margin": [m + shift for m in a.op_margin]})


def _solve(a: Assumptions, price: float, make, lo: float, hi: float) -> float | None:
    """二分求解使模型每股价值等于市价的参数偏移量，区间内无解则返回 None。"""
    if value(make(a, hi))["per_share"] < price:
        return None
    for _ in range(200):
        mid = (lo + hi) / 2
        if value(make(a, mid))["per_share"] < price:
            lo = mid
        else:
            hi = mid
    return (lo + hi) / 2


def reverse_dcf(a: Assumptions, price: float) -> float | None:
    """在其他假设不变的前提下，求解当前股价隐含的收入增速调整幅度（百分点）。"""
    return _solve(a, price, shift_growth, -0.40, 0.60)


def reverse_dcf_margin(a: Assumptions, price: float) -> float | None:
    """在增长路径不变的前提下，求解当前股价隐含的经营利润率调整幅度（百分点）。"""
    return _solve(a, price, shift_margin, -0.30, 0.60)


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

    # 小体量公司若一律取整会把所有现金流压成 0，按量级自动决定小数位
    scale = df["收入"].abs().max()
    nd = 0 if scale >= 100 else 1 if scale >= 10 else 2
    money = lambda v: f"{v:,.{nd}f}"

    pct = ["增速", "利润率"]
    show = df.copy()
    for col in show.columns:
        if col in pct:
            show[col] = show[col].map(lambda v: f"{v:.1%}")
        elif col == "折现因子":
            show[col] = show[col].map(lambda v: f"{v:.3f}")
        elif col != "年份":
            show[col] = show[col].map(money)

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
        f"| 预测期现值合计 | {money(r['pv_explicit'])} |",
        f"| 终值 | {money(r['terminal_value'])} |",
        f"| 终值现值 | {money(r['pv_terminal'])} |",
        f"| 终值占企业价值比重 | {r['terminal_share']:.1%} |",
        f"| 企业价值 EV | {money(r['ev'])} |",
        f"| 加：净现金 | {money(a.net_cash)} |",
        f"| 加：非经营性股权资产 | {money(a.other_assets)} |",
        f"| **股权价值** | **{money(r['equity'])}** |",
        f"| **每股价值** | **${r['per_share']:,.2f}** |",
        "",
    ]

    if price:
        upside = r["per_share"] / price - 1
        lines += [
            f"当前股价 **${price:,.2f}**，模型价值 **${r['per_share']:,.2f}**，"
            f"隐含空间 **{upside:+.1%}**。", "",
            "## 反向 DCF：市价要求什么", "",
            "反向 DCF 的用法不是算出精确数字，而是把「市价」翻译成「必须发生的经营结果」，"
            "再由你判断这些结果是否可信。下面分别只放松一个变量，其余假设全部不动。", "",
        ]

        g_shift = reverse_dcf(a, price)
        lines += ["### 只调增速", ""]
        if g_shift is None:
            lines += [
                "**在合理区间内无解**：即使每年收入增速比基准情形高 60 个百分点，"
                "模型价值仍达不到当前股价。这说明市价无法仅靠「增长更快」来解释，"
                "差距出在利润率或估值口径上。", "",
            ]
        else:
            implied = shift_growth(a, g_shift)
            rev10 = project(implied)["收入"].iloc[-1]
            lines += [
                f"收入增速需要比基准情形**{'高' if g_shift > 0 else '低'} "
                f"{abs(g_shift) * 100:.1f} 个百分点（每年）**，"
                f"即十年路径为 {', '.join(f'{g:.1%}' for g in implied.growth[:5])} …",
                "",
                f"对应 {a.base_year + len(a.growth)} 年收入 **{rev10:,.1f} 十亿美元**"
                f"（今天的 {rev10 / a.base_revenue:,.1f} 倍）。", "",
            ]

        m_shift = reverse_dcf_margin(a, price)
        lines += ["### 只调利润率", ""]
        if m_shift is None:
            lines += [
                "**在合理区间内无解**：即使经营利润率比基准情形高 60 个百分点，"
                "模型价值仍达不到当前股价。", "",
            ]
        else:
            lines += [
                f"各年 GAAP 经营利润率需要比基准情形**{'高' if m_shift > 0 else '低'} "
                f"{abs(m_shift) * 100:.1f} 个百分点**，"
                f"即终局利润率 **{a.op_margin[-1] + m_shift:.1%}**。", "",
                "判断标准：终局利润率是否超过了同行业最优秀公司的实际水平。"
                "如果超过，说明市价隐含的不是「经营改善」而是「重新定义行业上限」。", "",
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
