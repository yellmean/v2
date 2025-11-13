# backend/schemas.py
from __future__ import annotations
from pydantic import BaseModel, ConfigDict, Field
from datetime import date, datetime

# ------------- 公共配置 -------------
class ORMBase(BaseModel):
    model_config = ConfigDict(from_attributes=True)

# ------------- 公司 -------------
class CompanyOut(ORMBase):
    id: int
    companyCode: str
    bk: str 
    bkOriginal: str 
    businessScope: str 
    companyProfile: str 
    companyProfileOriginal: str 
    companyScope: str 
    close: str 
    coreTheme: str 
    listingDate: str 
    listingType: str 
    circulationCapital: str 
    circulationValue: str 
    mainBusiness: str 
    mainBusinessOriginal: str 
    totalMarketValue: str 
    pb: str 
    pe: str 
    securityCode: str 
    securityShortName: str 
    totalCapital: str 
    businessProducts: str 
    changePercent: str 

# ------------- 逐笔明细 -------------
class FscjBigDetailOut(ORMBase):
    id: int
    marketCode: str
    stockCode: str
    stockName: str
    tradeDate: date
    tradeTime: str
    bs: int = Field(description="1 sell 2 buy")
    price: float
    volume: int
    amount: int

# ------------- 汇总 -------------
class FscjBigSummaryOut(ORMBase):
    id: int
    marketCode: str
    stockCode: str
    stockName: str
    tradeDate: date
    buyTimes: int = 0
    buyTotalAmount: int = 0
    buyTotalVolume: int = 0
    buyAvgPrice: float = 0.0
    sellTimes: int = 0
    sellTotalAmount: int = 0
    sellTotalVolume: int = 0
    sellAvgPrice: float = 0.0
    buyRealAmount: int = 0
    buyRealVolume: int = 0
    buyRealPrice: float = 0.0

# ------------- 实时行情 -------------
class RealQuoteOut(ORMBase):
    id: int
    tradeDate: date
    latestPrice: str
    changePercent: str
    changeAmount: str
    volume: str
    turnover: str
    amplitude: str
    turnoverRate: str
    peTTM: str
    volumeRatio: str
    stockCode: str
    marketCode: str
    stockName: str
    dayHigh: str
    dayLow: str
    openPrice: str
    closePrev: str
    totalMarketCap: str
    floatMarketCap: str
    pbRatio: str
    listingDate: str
    totalShares: str
    floatShares: str

