# Redwire Corporation（NYSE: RDW）

> 首轮分析完成于 2026-08-16｜股价 **$13.58**（2026-08-14 收盘）｜基本股市值约 **33.8 亿美元**｜企业价值约 **28.8 亿美元**
> **结论：回避。Q2 经营有改善，现价约 6 倍 2026 年销售收入，买的是尚未完成的转型；首仓价不高于 $6。**

---

## 一页纸

**这是什么生意**：航天分系统与任务硬件（太阳翼、航天器平台、微重力载荷）加上 2025 年买来的战术无人机 OEM（Stalker / Penguin / Octopus）。Space 按完工百分比记账，Defense Tech 以交货为主。

**现在发生了什么**：2026 Q2 收入 1.171 亿美元（+89.6%），毛利率 27.8%，Defense 已占 53%。合并增长主要来自 Edge Autonomy。Space 仍同比微降，账面对账单仅 0.37。公司靠 ATM 把现金堆到 5.58 亿，股数 18 个月从 0.67 亿扩到 2.49 亿。

**关键变化**：从「亏损的航天滚动收购体」转向「空间 + 无人机」。方向对，质量未到：调整后 EBITDA 仍负、H1 自由现金流 −4,804 万、KPMG 对 2025 年内控否定、创始股东 AEI 已减持到 5% 以下。

**价格公道吗**：不公道。基准 DCF $3.05，牛市 DCF $7.70；五年基准退出 3–4 倍销售对应 $11–14，年化约 −4% 到 +1%。现价要求 2030 年仍给约 8 倍销售，才能换来 15% 年化。

---

## 关键数字（2026 Q2，截止 2026-06-30）

| 项目 | 数值 | 同比 / 说明 |
|---|---:|---:|
| 总收入 | **1.171 亿美元** | **+89.6%** |
| Space / Defense | 0.552 / **0.619** 亿 | Space −2.6%；Defense 成为主体 |
| GAAP 毛利率 | **27.8%** | 上年同期 −30.9%；当季 EAC 净零 |
| GAAP 经营亏损 | 2,209 万美元 | 利润率 −18.9% |
| 调整后 EBITDA | **−323 万美元** | 仍含 1,255 万研发 |
| 自由现金流 | **−3,534 万美元** | 存货与合同资产占用 |
| 合同 backlog | **5.421 亿美元** | 环比 +8.8%；Space 3.22 / Defense 2.20 |
| 账面对账单 | 1.42（Space **0.37**） | LTM 1.52 |
| 现金 / 有息负债 | 5.58 亿 / 0.48 亿 | Q2 ATM 净额约 4.88 亿 |
| 已发行普通股 | **2.492 亿** | 2024 年末 0.670 亿 |
| 2026 收入指引 | **4.50–5.00 亿美元** | 中值同比 +41.6%；H1 已完成 2.14 亿 |

**最容易犯的错误**：把并表增速当成有机增长；用调整后 EBITDA 或 27.8% 单季毛利率外推；把 5.6 亿现金当成每股价值而不除以 2.5 亿股；用 Rocket Lab 的市销率给一家分系统+无人机合同商定价。

---

## 阅读顺序

1. [10_投资备忘录](10_投资备忘录.md)
2. [04_财务分析](04_财务分析.md)
3. [07_风险与空头论点](07_风险与空头论点.md)

| 文件 | 内容 | 一句话结论 |
|---|---|---|
| [01_商业模式](01_商业模式.md) | 钱从哪来 | 两套完全不同的收入确认；能赚钱的是无人机交货，不是航天开发合同 |
| [02_行业格局](02_行业格局.md) | 赛道与竞争 | 战术无人机需求真，竞争也真；Space 供给并不稀缺 |
| [03_护城河](03_护城河.md) | 凭什么持续赚 | 有资格清单，没有被 ROIC 验证的护城河 |
| [04_财务分析](04_财务分析.md) | 数字说了什么 | Q2 利润表改善，现金和分母没有 |
| [05_管理层与治理](05_管理层与治理.md) | 谁在配置资本 | Buy-and-build + ATM；AEI 已套现；内控否定意见 |
| [06_核心KPI](06_核心KPI.md) | 该盯哪几个数 | 分部落地 B2B、EAC、Defense 利润、股数、FCF |
| [07_风险与空头论点](07_风险与空头论点.md) | 我可能错在哪 | 最强空头逻辑是用股票买增长再摊薄每股 |
| [08_估值](08_估值.md) | 值多少钱 | 主尺是五年退出倍数；基准约 10–12 美元，现价偏贵 |
| [09_催化剂与跟踪](09_催化剂与跟踪.md) | 什么时候复查 | 下一决策点是 Q3 财报 |
| [10_投资备忘录](10_投资备忘录.md) | 结论与纪律 | 回避；不高于 6 美元才考虑小仓 |

## 数据与模型

- `data/income_*.csv`、`balance_*.csv`、`cashflow_*.csv`：SEC Company Facts。
- `data/financial_summary.md`：年度比率与 TTM。
- `data/profile.json`：2026-08-14 收盘与 TTM 快照。
- `data/peers.md`：价格对照（yfinance 本轮限流，未生成倍数表）。
- [数据真实性核验](notes/数据真实性核验.md)
- [关键时间线](notes/时间线.md)
- `models/dcf_{bear,base,bull}.json` 与 `valuation_*.md`
- `models/exit_{bear,base,bull}_5y.md`

```powershell
$env:PYTHONIOENCODING="utf-8"
.\.venv\Scripts\python.exe scripts\fetch_sec_data.py --company RDW --years 6
.\.venv\Scripts\python.exe scripts\ratios.py --company RDW
.\.venv\Scripts\python.exe scripts\valuation.py --company RDW --scenario base --price 13.58
.\.venv\Scripts\python.exe scripts\exit_multiple.py --company RDW --years 5 --price 13.58 --multiples 2 2.5 3 3.5 4 5 6 8
```

## 主要信息来源

- [2026 Q2 10-Q](https://www.sec.gov/Archives/edgar/data/1819810/000181981026000124/rdw-20260630.htm)
- [2026 Q2 业绩公告](https://www.sec.gov/Archives/edgar/data/1819810/000181981026000121/exhibit991redwire06302026e.htm)
- [2025 10-K](https://www.sec.gov/Archives/edgar/data/1819810/000181981026000029/rdw-20251231.htm)
- [2026 DEF 14A](https://www.sec.gov/Archives/edgar/data/1819810/000181981026000050/rdw-20260410.htm)
- 2026 Q2 电话会（2026-08-06）

> 本目录是个人研究笔记，不构成投资建议。
