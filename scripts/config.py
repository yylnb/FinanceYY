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
    "GIGA": Company(
        code="GIGA",
        ticker="603986.SS",
        name="兆易创新",
        folder="SH.603986（兆易创新）",
        currency="CNY",
        market="CN",
        peers=["688008.SS", "603160.SS", "002049.SZ"],
    ),
}


def get(code: str) -> Company:
    key = code.upper()
    if key not in COMPANIES:
        raise SystemExit(
            f"未知公司代号 {code!r}，可选：{', '.join(COMPANIES)}"
        )
    return COMPANIES[key]
