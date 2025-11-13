from tortoise.models import Model
from tortoise import fields

# 公司
class Company(Model):
    id                     = fields.IntField(pk=True, help_text="主键")
    companyCode            = fields.CharField(max_length=64, unique=True, help_text="公司代码（唯一标识）")
    bk                     = fields.TextField(null=True, help_text="所属板块列表")
    bkOriginal             = fields.TextField(null=True, help_text="原始板块列表")
    businessScope          = fields.TextField(null=True, help_text="经营范围")
    companyProfile         = fields.TextField(null=True, help_text="公司简介")
    companyProfileOriginal = fields.TextField(null=True, help_text="公司简介原文")
    companyScope           = fields.TextField(null=True, help_text="公司业务领域")
    close                  = fields.CharField(max_length=64, null=True, help_text="收盘价")
    coreTheme              = fields.TextField(null=True, help_text="核心题材")
    listingDate            = fields.CharField(max_length=64, null=True, help_text="上市日期")
    listingType            = fields.CharField(max_length=64, null=True, help_text="上市类型")
    circulationCapital     = fields.CharField(max_length=64, null=True, help_text="流通股本")
    circulationValue       = fields.CharField(max_length=64, null=True, help_text="流通市值")
    mainBusiness           = fields.TextField(null=True, help_text="主营业务")
    mainBusinessOriginal   = fields.TextField(null=True, help_text="主营业务原文")
    totalMarketValue       = fields.CharField(max_length=64, null=True, help_text="总市值")
    pb                     = fields.CharField(max_length=64, null=True, help_text="市净率")
    pe                     = fields.CharField(max_length=64, null=True, help_text="市盈率")
    securityCode           = fields.CharField(max_length=64, null=True, help_text="证券代码")
    securityShortName      = fields.CharField(max_length=100, null=True, help_text="证券简称")
    totalCapital           = fields.CharField(max_length=64, null=True, help_text="总股本")
    businessProducts       = fields.TextField(null=True, help_text="主营产品")
    changePercent          = fields.CharField(max_length=64, null=True, help_text="涨跌幅")

    class Meta:
        table = "companies"
        unique_together = ("companyCode",)
        description = "A股公司概念信息"


# 交易日历
class Calendar(Model):
    """交易日历模型，对应数据库表"""
    id             = fields.IntField(pk=True, autoincrement=True)
    zrxh           = fields.IntField(description="周期序号（1-7，对应周一到周日）")
    jybz           = fields.CharField(max_length=1, description="交易标识（1=交易日，0=休市）")
    jyrq           = fields.DateField(unique=True, description="交易日期（YYYY-MM-DD）")

    class Meta:
        table = "calendar"
        unique_together = ("jyrq",)
        description = "A股交易日历"

# 实时行情
class RealQuote(Model):
    id             = fields.IntField(pk=True, help_text="主键")
    tradeDate      = fields.DateField(help_text="交易日期")
    latestPrice    = fields.CharField(max_length=64, help_text="最新价, f2")
    changePercent  = fields.CharField(max_length=64, help_text="涨跌幅, f3")
    changeAmount   = fields.CharField(max_length=64, help_text="涨跌额, f4")
    volume         = fields.CharField(max_length=64, help_text="成交量, f5")
    turnover       = fields.CharField(max_length=64, help_text="成交额, f6")
    amplitude      = fields.CharField(max_length=64, help_text="振幅, f7")
    turnoverRate   = fields.CharField(max_length=64, help_text="换手率, f8")
    peTTM          = fields.CharField(max_length=64, help_text="动态市盈率, f9")
    volumeRatio    = fields.CharField(max_length=64, help_text="量比, f10")
    stockCode      = fields.CharField(max_length=20, help_text="股票代码, f12")
    marketCode     = fields.CharField(max_length=20, help_text="市场代码, f13, 1-沪市 0-深市")
    stockName      = fields.CharField(max_length=100, help_text="股票名称, f14")
    dayHigh        = fields.CharField(max_length=64, help_text="最高价, f15")
    dayLow         = fields.CharField(max_length=64, help_text="最低价, f16")
    openPrice      = fields.CharField(max_length=64, help_text="开盘价, f17")
    closePrev      = fields.CharField(max_length=64, help_text="昨收价, f18")
    totalMarketCap = fields.CharField(max_length=64, help_text="总市值, f20")
    floatMarketCap = fields.CharField(max_length=64, help_text="流通市值, f21")
    pbRatio        = fields.CharField(max_length=64, help_text="市净率, f23")
    listingDate    = fields.CharField(max_length=64, help_text="上市日期, f26")
    totalShares    = fields.CharField(max_length=64, help_text="总股本, f38")
    floatShares    = fields.CharField(max_length=64, help_text="流通股本, f39")

    class Meta:
        table = "real_quote"
        unique_together = ("tradeDate", "stockCode")
        description = "A股实时行情"


# 分时成交大单明细
class FscjBigDetail(Model):
    id            = fields.IntField(pk=True, help_text="主键")
    marketCode    = fields.CharField(max_length=10, help_text="市场代码，0-深市 1-沪市")
    stockCode     = fields.CharField(max_length=20, help_text="股票代码")
    stockName     = fields.CharField(max_length=100, help_text="股票简称")
    tradeDate     = fields.DateField(help_text="交易日期")
    tradeTime     = fields.CharField(max_length=10, help_text="成交时间")
    bs            = fields.SmallIntField(help_text="买卖方向：1-卖出 2-买入")
    price         = fields.FloatField(help_text="成交价格(元)")
    volume        = fields.IntField(help_text="成交手数")
    amount        = fields.IntField(help_text="成交金额(元)")

    class Meta:
        table = "fscj_big_detail"
        unique_together = ("stockCode", "tradeDate", "tradeTime")
        description = "A股分时成交大单明细"


# 分时成交大单统计
class FscjBigSummary(Model):
    id              = fields.IntField(pk=True, help_text="主键")
    marketCode      = fields.CharField(max_length=10, help_text="市场代码")
    stockCode       = fields.CharField(max_length=20, help_text="股票代码")
    stockName       = fields.CharField(max_length=100, help_text="股票名称")
    tradeDate       = fields.DateField(help_text="交易日期")
    buyTimes        = fields.IntField(default=0, help_text="买入次数")
    buyTotalAmount  = fields.BigIntField(default=0, help_text="买入总额")
    buyTotalVolume  = fields.BigIntField(default=0, help_text="买入总量")
    buyAvgPrice     = fields.FloatField(default=0.0, help_text="买入均价")
    sellTimes       = fields.IntField(default=0, help_text="卖出次数")
    sellTotalAmount = fields.BigIntField(default=0, help_text="卖出总额")
    sellTotalVolume = fields.BigIntField(default=0, help_text="卖出总量")
    sellAvgPrice    = fields.FloatField(default=0.0, help_text="卖出均价")
    buyRealAmount   = fields.BigIntField(default=0, help_text="净买入额")
    buyRealVolume   = fields.BigIntField(default=0, help_text="净买入量")
    buyRealPrice    = fields.FloatField(default=0.0, help_text="净买入均价")

    class Meta:
        table = "fscj_big_summary"
        unique_together = ("stockCode", "tradeDate")
        description = "A股分时成交大单统计"

