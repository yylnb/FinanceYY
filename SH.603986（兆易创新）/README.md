# 兆易创新 (603986.SH)

> 状态：**待分析**

开工步骤：把 `templates/company/` 里的文件复制到本目录，然后运行

```powershell
$env:PYTHONIOENCODING="utf-8"
.\.venv\Scripts\python.exe scripts\fetch_market_data.py --company GIGA
.\.venv\Scripts\python.exe scripts\ratios.py --company GIGA
```

A 股数据 yfinance 质量一般，建议装 `akshare` 或 `Tushare` 补充，并以巨潮资讯网的年报原文为准。

## 开工前先记住

周期 + 成长 + 国产替代叙事的混合体，**三条线要分开评估再合并**。

- 核心 KPI：NOR Flash 全球份额与价格、MCU 出货与下游景气（工控/汽车/消费）、自研 DRAM 的量产进度与良率、晶圆代工产能保障。
- 周期属性来自存储价格，成长属性来自 MCU 与 DRAM 的品类扩张，叙事属性来自国产替代。**三者的估值方法不同，混在一起看必然算不清。**
- A 股估值体系与美股不同，可比公司要用 A 股同业（如韦尔股份、纳芯微、士兰微），不要直接套美股倍数。
- **国产替代的兑现节奏通常慢于市场预期**，这是 A 股半导体最常见的估值陷阱。要用实际份额数据而不是政策文件来验证。
- 关注交易所问询函——A 股的问询函往往直指财务疑点，是最好的空头线索来源。
