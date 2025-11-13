import os
import secrets
import aiohttp
from fastapi import FastAPI, Query, Depends, HTTPException, status
from fastapi.security import HTTPBasic, HTTPBasicCredentials
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse  # 用于直接返回静态文件
from fastapi.middleware.cors import CORSMiddleware
from tortoise.queryset import QuerySet
from tortoise.contrib.fastapi import register_tortoise
from datetime import date, timedelta
from collections import defaultdict
from typing import List, Dict, Annotated


from config import config
from models import Company, RealQuote, FscjBigDetail, FscjBigSummary, Calendar
from webui.schemas import CompanyOut, RealQuoteOut, FscjBigDetailOut, FscjBigSummaryOut

app = FastAPI(title="Stock API")

# 跨域
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# 身份验证
security = HTTPBasic()

# 验证逻辑（全局共享）
def verify_credentials(credentials: Annotated[HTTPBasicCredentials, Depends(security)]):
    correct_username = secrets.compare_digest(credentials.username, "df5c")
    correct_password = secrets.compare_digest(credentials.password, "ttchir2025")
    
    if not (correct_username and correct_password):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="用户名或密码错误",
            headers={"WWW-Authenticate": "Basic"},
        )
    # 可返回用户信息（如用户ID、权限等），供后续逻辑使用
    return {"username": credentials.username, "role": "admin"}

# 设置全局依赖（关键：所有路由自动生效）
app.router.dependencies.append(Depends(verify_credentials))


# 静态文件：前端文件
# app.mount("/static", StaticFiles(directory="webui/templates"), name="static")
app.mount("/static", StaticFiles(directory="webui/static"), name="static")

# ------------------- API -------------------
#首页直接挂载index.html
@app.get("/")
async def read_root():
    return FileResponse(os.path.join("webui/static", "index.html"))


@app.get("/summary")
async def read_root():
    return FileResponse(os.path.join("webui/static", "summary.html"))


@app.get("/api/stock")
async def get_ticks(
    page: int = Query(1, ge=1),
    size: int = Query(50, le=200),
    stock: str | None = Query('000001'),
    bs: int = Query(0)
):
    offset = (page - 1) * size
    query: QuerySet = FscjBigDetail.all().order_by("-tradeDate", "-tradeTime")
    if stock is not None and stock.strip() != "":
        query = query.filter(stockCode=stock.strip())
    if bs != 0:
        query = query.filter(bs=bs)

    rows = await query.offset(offset).limit(size)
    total = await query.count()

    return {
            "data": [FscjBigDetailOut.from_orm(t) for t in rows], 
            "total": total,
            "page": page,
            "size": size
    }


@app.get("/api/company")
async def company(
    stock: str = Query('000001')
):
    query: QuerySet = Company.filter(securityCode=stock).first()
    row = await query
    return {
            "data": CompanyOut.from_orm(row)
            }


@app.get("/api/bk")
async def get_all_bk():
    query: QuerySet = Company.all().values("bk")
    rows = await query
    bks = set()
    [ bks.update(r["bk"].strip(",").split(",")) for r in rows ]
    return {
            "data": bks,
            "total": len(bks)
            }


@app.get("/api/bk/stocks")
async def get_bk_stocks(
    bk: str = Query('固态电池')
):
    rows = await Company.filter(bk__contains=bk)
    return [CompanyOut.from_orm(t).model_dump(include={"securityCode", "securityShortName"})
            for t in rows]


# 代理东财实时行情接口
@app.get("/api/qt/stock/get")
async def get_real_quote(
        invt: int = Query(2),
        fltt: int = Query(1),
        dect: int = Query(1),
        ut: str = Query('fa5fd1943c7b386f172d6893dbfba10b'),
        fields: str = Query('f58,f734,f107,f57,f43,f59,f169,f301,f60,f170,f152,f177,f111,f46,f44,f45,f47,f260,f48,f261,f279,f277,f278,f288,f19,f17,f531,f15,f13,f11,f20,f18,f16,f14,f12,f39,f37,f35,f33,f31,f40,f38,f36,f34,f32,f211,f212,f213,f214,f215,f210,f209,f208,f207,f206,f161,f49,f171,f50,f86,f84,f85,f168,f108,f116,f167,f164,f162,f163,f92,f71,f117,f292,f51,f52,f191,f192,f262,f294,f295,f269,f270,f256,f257,f285,f286,f748,f747'),
        secid: str = Query('0.000001')
):
    url = 'https://push2.eastmoney.com/api/qt/stock/get'
    params = { 'invt': str(invt), 'fltt': str(fltt), 'dect': str(dect), 'ut': ut, 'fields': fields, 'secid': secid }
    # print(params)
    headers = {
        "Accept": "*/*",
        "Accept-Encoding": "gzip, deflate, br, zstd",
        "Accept-Language": "zh-CN,zh;q=0.9",
        "Cache-Control": "no-cache",
        "Connection": "keep-alive",
        "Host": "push2.eastmoney.com",
        "Pragma": "no-cache",
        "Referer": "https://quote.eastmoney.com/center/gridlist.html",
        "Sec-Fetch-Dest": "script",
        "Sec-Fetch-Mode": "no-cors",
        "Sec-Fetch-Site": "same-site",
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
                  "AppleWebKit/537.36 (KHTML, like Gecko) "
                  "Chrome/139.0.0.0 Safari/537.36",
        "sec-ch-ua": '"Not;A=Brand";v="99", "Google Chrome";v="139", "Chromium";v="139"',
        "sec-ch-ua-mobile": "?0",
        "sec-ch-ua-platform": '"Windows"',
    }
    async with aiohttp.ClientSession() as session:
        async with session.get(url, params=params, headers=headers) as resp:
            data = await resp.json(content_type=None)
            return data


@app.get("/api/summary/fordate")
async def summary_for_date(
    td: date = Query(date.today()),
):
    query: QuerySet = FscjBigSummary.filter(tradeDate=td).order_by("-buyRealAmount")
    rows = await query
    total = await query.count()

    return {
            "data": [FscjBigSummaryOut.from_orm(t) for t in rows],
            "total": total,
    }


@app.get("/api/detail/bigfscj")
async def detail_big_fscj(
    page: int = Query(1, ge=1),
    size: int = Query(50, le=200),
    stock: str | None = Query('000001'),
    bs: int = Query(0)
):
    offset = (page - 1) * size
    query: QuerySet = FscjBigDetail.filter(tradeDate__gte=date.today() - timedelta(days=1)).order_by("-tradeDate", "-tradeTime")
    if stock is not None and stock.strip() != "":
        query = query.filter(stockCode=stock.strip())
    if bs != 0:
        query = query.filter(bs=bs)

    rows = await query.offset(offset).limit(size)
    total = await query.count()

    return {
            "data": [FscjBigDetailOut.from_orm(t) for t in rows], 
            "total": total,
            "page": page,
            "size": size
    }

@app.get("/api/summary/bigfscj")
async def summary_big_fscj(
    stock: str | None = Query('000001'),
    days: int | None = Query(60)
):
    trading_days = await Calendar.filter(jybz="1", jyrq__lte=date.today()).order_by("-jyrq").limit(days).values_list("jyrq", flat=True)
    if not trading_days:
        return {
            "data": [],
            "stock": stock.strip() if stock and stock.strip() else "",
            "total": 0
        }

    query: QuerySet = FscjBigSummary.filter(tradeDate__in=trading_days).order_by("-tradeDate", "-buyRealAmount")
    if stock is not None and stock.strip() != "":
        query = query.filter(stockCode=stock.strip())

    rows = await query

    data_by_date: Dict[date, FscjBigSummary] = defaultdict(None)
    for row in rows:
        # 若同一日期有多条数据，按原有排序（-tradeDate, -buyRealAmount）取第一条
        if row.tradeDate not in data_by_date:
            data_by_date[row.tradeDate] = row

    # 3. 步骤3：日期匹配与补全（核心逻辑）
    completed_data: List[Dict] = []
    for trade_date in trading_days:
        # 3.1 有实际数据：使用查询结果，按原有格式序列化
        if trade_date in data_by_date:
            real_row = data_by_date[trade_date]
            serialized = FscjBigSummaryOut.from_orm(real_row).model_dump(
                include={"tradeDate", "buyTotalAmount", "sellTotalAmount", "buyRealAmount"}
            )
        # 3.2 无实际数据：构造字段值为0的数据
        else:
            serialized = {
                "tradeDate": trade_date,  # 补全当前缺失的日期
                "buyTotalAmount": 0,      # 目标字段填0
                "sellTotalAmount": 0,     # 目标字段填0
                "buyRealAmount": 0        # 目标字段填0
            }
        completed_data.append(serialized)

    # 4. 步骤4：返回结果（补全后的数据总数=交易日总数，total按补全后计数）
    return {
        "data": completed_data,
        "stock": stock.strip() if stock and stock.strip() else "",
        "total": len(completed_data)  # 补全后的数据总数=交易日数量
    }


@app.get("/api/stocks/realquote")
async def stocks_real_quote():
    rows = await RealQuote.filter(tradeDate=date.today())
    return [RealQuoteOut.from_orm(t).model_dump(include={"marketCode", "stockCode", "stockName"}) 
            for t in rows]


@app.get("/api/stocks/bigfscj")
async def stocks_big_fscj():
    rows = await FscjBigSummary.all().distinct().values("stockCode", "stockName")
    return [{
        "stockCode": r["stockCode"],
        "stockName": r["stockName"]
        }    
        for r in rows
    ]


@app.get("/api/summary/search")
async def search_summary(
    date: date = Query(...),
    page: int = Query(1, ge=1),
    size: int = Query(50, le=200)
):
    offset = (page - 1) * size
    rows = await StockSummary.filter(trade_date=date) \
                             .order_by("-buy_real_amount") \
                             .offset(offset).limit(size)
    total = await StockSummary.filter(trade_date=date).count()
    return {"data": [SummaryOut.from_orm(s) for s in rows], "total": total}


@app.get("/api/detail")
async def get_detail(code: str, date: date):
    rows = await StockTick.filter(code=code, timestamp__gte=date, timestamp__lt=date+timedelta(days=1)) \
                          .order_by("timestamp")
    return {"data": [TickOut.from_orm(t) for t in rows]}

# ------------------- Tortoise -------------------

register_tortoise(
    app,
    db_url=os.getenv("DB_URL", f"sqlite://{config.db_path}"),
    modules={"models": ["models"]},
    generate_schemas=True,
    add_exception_handlers=True,
)

if __name__ == "__main__":
    import uvicorn
    uvicorn.run("webui.app:app", host="127.0.0.1", port=8000, reload=True)
