# Micron Technology (MU)

> 状态：**待分析**

开工步骤：把 `templates/company/` 里的文件复制到本目录，然后运行

```powershell
$env:PYTHONIOENCODING="utf-8"
.\.venv\Scripts\python.exe scripts\fetch_market_data.py --company MU --years 20
.\.venv\Scripts\python.exe scripts\ratios.py --company MU
```

## 开工前先记住

这是本清单里周期性最强的标的，**分析权重必须和谷歌完全不同**。

- **禁止用 PE 估值。** 周期顶部盈利最高、PE 最低，看起来最便宜时恰恰最危险。用 PB 的历史分位判断周期位置。
- 行情数据回溯 20 年，才能覆盖足够多的完整周期。
- 核心 KPI：DRAM / NAND 位元出货增速、ASP、库存天数、行业资本开支、稼动率、HBM 产能与订单。
- 核心问题：HBM 带来的这轮景气，是 AI 驱动的结构性变化，还是又一轮会均值回归的普通周期？这个判断决定了该给多少倍 PB。
- 注意与 Alphabet 的相关性——美光的最大客户群就是正在疯狂扩产的超大规模厂商，这两个标的不构成分散。
