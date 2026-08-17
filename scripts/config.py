"""公司清单与全局路径配置。

新增公司时只需在 COMPANIES 里加一条，脚本会自动把数据写进对应目录。
folder 必须与仓库根目录下的实际文件夹名完全一致。
"""

from __future__ import annotations

from dataclasses import dataclass, field
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DATA_DIR = ROOT / "data"


@dataclass(frozen=True)
class Company:
    code: str           # 内部代号，用于命令行 --company
    ticker: str         # yfinance 代码
    name: str
    folder: str
    currency: str
    market: str         # US / HK / CN
    cik: str | None = None          # SEC CIK，仅美股
    peers: list[str] = field(default_factory=list)

    @property
    def path(self) -> Path:
        return ROOT / self.folder

    @property
    def data_path(self) -> Path:
        return self.path / "data"


COMPANIES: dict[str, Company] = {
    "AAPL": Company(
        code="AAPL",
        ticker="AAPL",
        name="Apple Inc. 苹果",
        folder="US.AAPL（苹果）",
        currency="USD",
        market="US",
        cik="0000320193",
        peers=["MSFT", "GOOGL", "META", "005930.KS", "SONY"],
    ),
    "GOOGL": Company(
        code="GOOGL",
        ticker="GOOGL",
        name="Alphabet Inc. 谷歌",
        folder="US.GOOGL（谷歌A）",
        currency="USD",
        market="US",
        cik="0001652044",
        peers=["MSFT", "META", "AMZN", "AAPL"],
    ),
    "META": Company(
        code="META",
        ticker="META",
        name="Meta Platforms",
        folder="US.META（Meta）",
        currency="USD",
        market="US",
        cik="0001326801",
        peers=["GOOGL", "SNAP", "PINS", "AMZN", "AAPL", "0700.HK"],
    ),
    "MSFT": Company(
        code="MSFT",
        ticker="MSFT",
        name="Microsoft 微软",
        folder="US.MSFT（微软）",
        currency="USD",
        market="US",
        cik="0000789019",
        peers=["GOOGL", "AMZN", "ORCL", "AAPL", "AVGO", "SAP"],
    ),
    "MU": Company(
        code="MU",
        ticker="MU",
        name="Micron Technology 美光科技",
        folder="US.MU（美光科技）",
        currency="USD",
        market="US",
        cik="0000723125",
        peers=["005930.KS", "000660.KS", "WDC", "STX"],
    ),
    "SNDK": Company(
        code="SNDK",
        ticker="SNDK",
        name="Sandisk Corporation 闪迪",
        folder="US.SNDK（闪迪）",
        currency="USD",
        market="US",
        cik="0002023554",
        peers=["MU", "285A.T", "005930.KS", "000660.KS", "WDC", "STX"],
    ),
    "WDC": Company(
        code="WDC",
        ticker="WDC",
        name="Western Digital Corporation 西部数据",
        folder="US.WDC（西部数据）",
        currency="USD",
        market="US",
        cik="0000106040",
        peers=["STX", "SNDK", "MU", "005930.KS"],
    ),
    "NVDA": Company(
        code="NVDA",
        ticker="NVDA",
        name="NVIDIA Corporation 英伟达",
        folder="US.NVDA（英伟达）",
        currency="USD",
        market="US",
        cik="0001045810",
        peers=["AVGO", "AMD", "TSM", "INTC", "QCOM", "MRVL", "MSFT"],
    ),
    "AVGO": Company(
        code="AVGO",
        ticker="AVGO",
        name="Broadcom Inc. 博通",
        folder="US.AVGO（博通）",
        currency="USD",
        market="US",
        cik="0001730168",
        peers=["NVDA", "MRVL", "QCOM", "AMD", "TXN", "MSFT", "ORCL"],
    ),
    "MRVL": Company(
        code="MRVL",
        ticker="MRVL",
        name="Marvell Technology 迈威尔科技",
        folder="US.MRVL（迈威尔科技）",
        currency="USD",
        market="US",
        cik="0001835632",
        peers=["AVGO", "ANET", "CRDO", "MTSI", "NVDA", "AMD"],
    ),
    "INTC": Company(
        code="INTC",
        ticker="INTC",
        name="Intel 英特尔",
        folder="US.INTC（英特尔）",
        currency="USD",
        market="US",
        cik="0000050863",
        peers=["AMD", "NVDA", "TSM", "QCOM", "AVGO", "AMAT"],
    ),
    "NET": Company(
        code="NET",
        ticker="NET",
        name="Cloudflare",
        folder="US.NET（Cloudflare）",
        currency="USD",
        market="US",
        cik="0001477333",
        peers=["FSLY", "AKAM", "DDOG", "SNOW"],
    ),
    "BABA": Company(
        code="BABA",
        ticker="9988.HK",
        name="阿里巴巴",
        folder="HK.09988（阿里巴巴）",
        currency="CNY",
        market="HK",
        peers=["PDD", "JD", "0700.HK"],
    ),
    "700": Company(
        code="700",
        ticker="0700.HK",
        name="腾讯控股",
        folder="HK.00700（腾讯）",
        currency="HKD",
        market="HK",
        peers=["META", "GOOGL", "9988.HK", "3690.HK", "NTES"],
    ),
    "GIGA": Company(
        code="GIGA",
        ticker="603986.SS",
        name="兆易创新",
        folder="SH.603986（兆易创新）",
        currency="CNY",
        market="CN",
        peers=["688008.SS", "603160.SS", "002049.SZ"],
    ),
    "DML": Company(
        code="DML",
        ticker="001309.SZ",
        name="德明利",
        folder="SZ.001309（德明利）",
        currency="CNY",
        market="CN",
        peers=["301308.SZ", "688525.SS", "300475.SZ", "SIMO"],
    ),
    "LONGSYS": Company(
        code="LONGSYS",
        ticker="301308.SZ",
        name="江波龙",
        folder="SZ.301308（江波龙）",
        currency="CNY",
        market="CN",
        peers=["001309.SZ", "688525.SS", "300475.SZ", "SIMO"],
    ),
    "PERIC": Company(
        code="PERIC",
        ticker="688146.SS",
        name="中船特气",
        folder="SH.688146（中船特气）",
        currency="CNY",
        market="CN",
        peers=["688268.SS", "300346.SZ", "688106.SS", "688548.SS"],
    ),
    "JCET": Company(
        code="JCET",
        ticker="600584.SS",
        name="长电科技",
        folder="SH.600584（长电科技）",
        currency="CNY",
        market="CN",
        peers=["002156.SZ", "002185.SZ", "688362.SS", "AMKR", "3711.TW"],
    ),
    "INNO": Company(
        code="INNO",
        ticker="300308.SZ",
        name="中际旭创",
        folder="SZ.300308（中际旭创）",
        currency="CNY",
        market="CN",
        peers=["300502.SZ", "002281.SZ", "300394.SZ", "COHR", "LITE", "AAOI"],
    ),
    "HGTECH": Company(
        code="HGTECH",
        ticker="000988.SZ",
        name="华工科技",
        folder="SZ.000988（华工科技）",
        currency="CNY",
        market="CN",
        peers=["300308.SZ", "300502.SZ", "002281.SZ", "002008.SZ", "300394.SZ", "COHR"],
    ),
    "FII": Company(
        code="FII",
        ticker="601138.SS",
        name="工业富联",
        folder="SH.601138（工业富联）",
        currency="CNY",
        market="CN",
        peers=["002475.SZ", "000977.SZ", "2317.TW", "2382.TW", "JBL", "FLEX"],
    ),
    "JFT": Company(
        code="JFT",
        ticker="603005.SS",
        name="晶方科技",
        folder="SH.603005（晶方科技）",
        currency="CNY",
        market="CN",
        peers=["600584.SS", "002185.SZ", "002156.SZ", "3374.TW", "AMKR"],
    ),
    "LHD": Company(
        code="LHD",
        ticker="688017.SS",
        name="绿的谐波",
        folder="SH.688017（绿的谐波）",
        currency="CNY",
        market="CN",
        peers=["002472.SZ", "03952.HK", "002896.SZ", "6324.T", "301368.SZ", "300503.SZ"],
    ),
    "HSC": Company(
        code="HSC",
        ticker="688353.SS",
        name="华盛锂电",
        folder="SH.688353（华盛锂电）",
        currency="CNY",
        market="CN",
        peers=["300037.SZ", "002709.SZ", "002326.SZ", "300497.SZ"],
    ),
    "TFC": Company(
        code="TFC",
        ticker="300394.SZ",
        name="天孚通信",
        folder="SZ.300394（天孚通信）",
        currency="CNY",
        market="CN",
        peers=["300308.SZ", "300502.SZ", "300620.SZ", "300570.SZ", "688498.SS", "COHR", "LITE"],
    ),
    "CATL": Company(
        code="CATL",
        ticker="300750.SZ",
        name="宁德时代",
        folder="SZ.300750（宁德时代）",
        currency="CNY",
        market="CN",
        peers=["002594.SZ", "300014.SZ", "002074.SZ", "3931.HK", "373220.KS", "006400.KS"],
    ),
    "SANHUA": Company(
        code="SANHUA",
        ticker="002050.SZ",
        name="三花智控",
        folder="SZ.002050（三花智控）",
        currency="CNY",
        market="CN",
        peers=["002011.SZ", "601689.SS", "002126.SZ", "000887.SZ", "2050.HK"],
    ),
    "2050": Company(
        code="2050",
        ticker="2050.HK",
        name="三花智控",
        folder="HK.02050（三花智控）",
        currency="HKD",
        market="HK",
        peers=["002050.SZ", "601689.SS", "002126.SZ", "0179.HK", "1316.HK"],
    ),
    "RDW": Company(
        code="RDW",
        ticker="RDW",
        name="Redwire Corporation",
        folder="US.RDW（Redwire）",
        currency="USD",
        market="US",
        cik="0001819810",
        peers=["RKLB", "AVAV", "KTOS", "PL", "LUNR", "IRDM"],
    ),
}


def get(code: str) -> Company:
    key = code.upper()
    if key not in COMPANIES:
        raise SystemExit(
            f"未知公司代号 {code!r}，可选：{', '.join(COMPANIES)}"
        )
    return COMPANIES[key]
