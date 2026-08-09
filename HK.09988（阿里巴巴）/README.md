# 阿里巴巴 (9988.HK)

> 状态：**待分析**

开工步骤：把 `templates/company/` 里的文件复制到本目录，然后运行

```powershell
$env:PYTHONIOENCODING="utf-8"
.\.venv\Scripts\python.exe scripts\fetch_market_data.py --company BABA
.\.venv\Scripts\python.exe scripts\ratios.py --company BABA
```

港股数据 yfinance 覆盖不全，建议同时装 `akshare` 补充，并以港交所披露易的年报原文为准。

## 开工前先记住

业务差异极大的集团，**必须用 SOTP 分部估值，整体 PE 会严重误导**。

- 分部：淘天、云智能、国际数字商业、菜鸟、本地生活、大文娱、其他。每个分部匹配不同的可比公司和倍数。
- **记得扣除未分配的总部成本**，这一步最常被漏掉，会系统性高估估值。
- 核心 KPI：淘天的 CMR 增速与货币化率、云的增速与经调整 EBITA 利润率、回购节奏与净股数变化。
- 核心问题：电商份额在拼多多和抖音的夹击下能否守住？云与 AI 能否撑起重估？
- 注意 VIE 架构、双重上市、以及港股相对美股 ADR 的流动性折价。
- SOTP 几乎总能算出高于市价的结果。**如果算出来大幅低估，先怀疑自己的倍数太乐观**——市场给集团折价通常是有原因的。
