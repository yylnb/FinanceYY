# Cloudflare (NET)

> 状态：**待分析**

开工步骤：把 `templates/company/` 里的文件复制到本目录，然后运行

```powershell
$env:PYTHONIOENCODING="utf-8"
.\.venv\Scripts\python.exe scripts\fetch_market_data.py --company NET
.\.venv\Scripts\python.exe scripts\ratios.py --company NET
```

## 开工前先记住

高增长、GAAP 尚未盈利的 SaaS，**分析重点是增长质量而不是当期利润**。

- 估值用 EV/Sales 和远期 DCF，PE 无意义。
- 核心 KPI：净收入留存率（DNRR）、十万美元以上大客户数、Rule of 40（增速 + FCF 利润率）、CAC 回收期。
- **股权激励的稀释是这类公司最大的隐藏成本**，必须算清 SBC 占收入比和真实股数增长。很多 SaaS 的「调整后盈利」是把 SBC 加回去变出来的。
- 核心问题：Cloudflare 的边缘网络能否在 AI 推理时代变成第二增长曲线，还是会被超大规模厂商的自有边缘节点挤压？
- 注意这家公司提供的 Cloudflare Radar 数据，恰好是分析谷歌搜索份额的重要数据源。
