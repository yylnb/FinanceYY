"""退出倍数法：高增长公司的第二把尺子。

为什么需要它：
    对 EV/Sales 40 倍、GAAP 尚未盈利的公司，十年期 DCF 会把 80%~100% 的价值压进终值，
    结论对永续增长率和终局利润率极度敏感，实际上等于在猜。
    退出倍数法换一个问法——「N 年后收入到某个水平、市场给某个倍数，我的年化回报是多少」——
    把不可知的永续假设，换成一个可以和同行横向对照的倍数。

它同样不给出「正确价格」，只是把股价翻译成「必须同时成立的两个条件」：
    条件一：N 年后的收入规模（来自 dcf_<情景>.json 的增长路径）
    条件二：那时市场愿意给的 EV/Sales 倍数

用法:
    python scripts/exit_multiple.py --company NET --years 5
    python scripts/exit_multiple.py --company NET --years 5 --scenario bull
"""

from __future__ import annotations

import argparse
import json
import sys

import pandas as pd

import config
from valuation import Assumptions, project

DEFAULT_MULTIPLES = [8, 10, 12, 15, 20, 25]


def price_at_exit(revenue: float, multiple: float, net_cash: float, shares: float) -> float:
    return (revenue * multiple + net_cash) / shares


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--company", required=True)
    ap.add_argument("--scenario", default="base")
    ap.add_argument("--years", type=int, default=5, help="持有年数")
    ap.add_argument("--price", type=float, help="当前股价，缺省读 data/profile.json")
    ap.add_argument("--shares", type=float,
                    help="退出年的完全稀释股数（十亿股），缺省取 dcf 假设里的终局股数（偏保守）")
    ap.add_argument("--multiples", type=float, nargs="+", default=DEFAULT_MULTIPLES)
    args = ap.parse_args()

    c = config.get(args.company)
    a = Assumptions.load(c.path / "models" / f"dcf_{args.scenario}.json")
    if args.years > len(a.growth):
        raise SystemExit(f"持有年数 {args.years} 超出增长路径长度 {len(a.growth)}")

    price = args.price
    if price is None:
        price = json.loads((c.data_path / "profile.json").read_text(encoding="utf-8"))["currentPrice"]

    rev = project(a)["收入"].iloc[args.years - 1]
    exit_year = a.base_year + args.years

    # 缺省直接取 dcf 假设里的终局股数：它含全部可转债转股与长期 SBC 稀释，
    # 用在更早的退出年上偏保守，宁可低估回报也不高估
    shares = args.shares or a.shares

    rows = []
    for m in args.multiples:
        p = price_at_exit(rev, m, a.net_cash, shares)
        irr = (p / price) ** (1 / args.years) - 1
        rows.append({
            "退出 EV/Sales": f"{m:g}x",
            f"{exit_year} 年企业价值": f"{rev * m:,.0f}",
            "每股价值": f"${p:,.0f}",
            "相对现价": f"{p / price - 1:+.0%}",
            "年化回报": f"{irr:+.1%}",
        })

    lines = [
        f"# {c.name} 退出倍数回报表（{args.scenario} 情景，持有 {args.years} 年）", "",
        f"由 `scripts/exit_multiple.py` 生成。金额单位：十亿美元。", "",
        f"- 当前股价 **${price:,.2f}**",
        f"- {exit_year} 年收入 **{rev:,.1f}**（来自 `models/dcf_{args.scenario}.json` 的增长路径）",
        f"- 退出年完全稀释股数假设 **{shares:.3f}** 十亿股，净现金 {a.net_cash:,.1f}",
        "",
        "读法：每一行是一个「如果」。找到你认为最可能的那一行，它对应的年化回报就是你的预期收益。",
        "如果所有你觉得合理的行都给不出满意的回报，说明现价已经透支。", "",
        pd.DataFrame(rows).to_markdown(index=False), "",
    ]

    out = c.path / "models" / f"exit_{args.scenario}_{args.years}y.md"
    out.write_text("\n".join(lines), encoding="utf-8")
    print("\n".join(lines))
    print(f"\n已写入 {out}")


if __name__ == "__main__":
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    main()
