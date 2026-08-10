# Finance — 公司深度研究工作台

一个用来对少数几家公司做长期、可追溯研究的个人项目。核心原则是：**先搞懂生意，最后才谈价格**；**结论必须能被自己在半年后复查**。

## 关注清单

| 目录 | 公司 | 代码 | 类型 | 状态 |
|---|---|---|---|---|
| `US.GOOGL（谷歌A）` | Alphabet | GOOGL | 成熟现金牛 + AI 期权 | 已完成首轮 |
| `US.MU（美光科技）` | Micron | MU | 强周期成长 | 已完成首轮 |
| `US.NET（Cloudflare）` | Cloudflare | NET | 高增长 SaaS | 已完成首轮 |
| `US.SNDK（闪迪）` | Sandisk | SNDK |  | 已完成首轮 |
| `HK.09988（阿里巴巴）` | 阿里巴巴 | 9988.HK | 分部估值/困境反转 | 待开始 |
| `SH.603986（兆易创新）` | 兆易创新 | 603986.SS | 国产替代 + 周期 | 待开始 |

## 目录结构

```
docs/            方法论。写一次，长期复用
templates/       新增公司时复制这套空壳
scripts/         数据抓取、比率计算、估值模型
portfolio/       跨公司对比、观察清单、决策日志
<公司目录>/       每家公司同构的 01~10 分析文件 + data/models/notes
```

每家公司目录里的文件编号是固定的，含义见 `docs/00_分析框架.md`：

```
README.md          一页纸结论与索引（入口，先读这个）
01_商业模式.md      钱从哪来
02_行业格局.md      赛道与竞争
03_护城河.md        凭什么能持续赚
04_财务分析.md      数字说了什么
05_管理层与治理.md   谁在配置资本
06_核心KPI.md       该盯哪几个数
07_风险与空头论点.md  我可能错在哪
08_估值.md          值多少钱
09_催化剂与跟踪.md   什么时候复查
10_投资备忘录.md     结论、仓位、纪律
data/              脚本生成的 CSV 与指标表
models/            估值假设 JSON 与模型输出
notes/             电话会纪要、时间线、剪报
```

## 快速开始

首次使用先建虚拟环境并装依赖：

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
```

抓取数据并生成指标表：

```powershell
$env:PYTHONIOENCODING="utf-8"
.\.venv\Scripts\python.exe scripts\fetch_market_data.py --company GOOGL --years 15
.\.venv\Scripts\python.exe scripts\ratios.py --company GOOGL
.\.venv\Scripts\python.exe scripts\valuation.py --company GOOGL
```

可选的两个补充工具：

```powershell
# 可比公司倍数表（相对估值）
.\.venv\Scripts\python.exe scripts\peers.py --company NET --extra CRWD ZS
# 退出倍数回报表：DCF 不适用的高增长公司改用这个
.\.venv\Scripts\python.exe scripts\exit_multiple.py --company NET --years 5
```

**什么时候不该用 DCF**：如果终值占企业价值超过 80%，说明结论几乎全部由永续假设决定，DCF 只是在猜。此时应改用 `exit_multiple.py`，把问题从「值多少钱」换成「持有五年年化回报是多少」。详见 `docs/04_SaaS指标与估值.md`。

新增公司：在 `scripts/config.py` 的 `COMPANIES` 里加一条，把 `templates/company/` 复制成新目录，然后跑上面三条命令。

## 工作纪律

1. **一手资料优先。** 数字以 10-K/10-Q/年报为准，脚本抓的数据只是加速工具，关键结论必须回原文核对。所有引用都在文中标注来源与日期。
2. **先写论点再挖资料。** 开工时先在 `10_投资备忘录.md` 写下不超过三条核心逻辑和三条证伪条件，带着问题去查，否则容易读了几百页却得不出结论。
3. **区分事实与判断。** 文档里用「事实」记录可核查的数据，用「判断」记录自己的推论，两者不要混在一句话里。
4. **用 git 记录观点演化。** 每次更新提交一次，`git log` 就是自己的思维轨迹。半年后回看「当时为什么这么想、后来为什么改」，价值往往比分析本身更大。
5. **估值放最后。** 在没搞清楚生意之前算出来的 DCF 只是给结论找的借口。

## 免责声明

本仓库是个人研究笔记，包含大量主观判断和可能出错的假设，不构成任何投资建议。
