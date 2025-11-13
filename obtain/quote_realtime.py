import sys
import asyncio, aiohttp, math
from pathlib import Path
from datetime import date
from models import RealQuote

from obtain import init_db, close_db
from config import Config

URL       = "https://push2.eastmoney.com/api/qt/clist/get"
PAGE_SIZE = 100
CONC      = 20
BATCH     = 1000
PARAMS = {
    "np": "1",
    "fltt": "1",
    "invt": "2",
    "fs": "m:0+t:6,m:0+t:80,m:1+t:2,m:1+t:23",
    "fields": "f1,f2,f3,f4,f5,f6,f7,f8,f9,f10,f11,f12,f13,f14,f15,f16,f17,f18,f19,f20,f21,f23,f26,f38,f39",
    "fid": "f3",
    "pz": "500",
    "po": "1",
    "dect": "1",
    "ut": "fa5fd1943c7b386f172d6893dbfba10b",
}

FS_MARK = {
    "shanghai": "m:1+t:2,m:1+t:23",
    "shenzhen": "m:0+t:6,m:0+t:80",
    "beijing": "m:0+t:81+s:2048",
}        

HEADERS = {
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


async def fetch_page(session, sem, page):
    async with sem:
        async with session.get(URL, params={**PARAMS, "pn": page}, headers=HEADERS) as resp:
            data = await resp.json(content_type=None)
            return [
                RealQuote(**{
                    "tradeDate": date.today(),
                    "latestPrice": item["f2"],
                    "changePercent": item["f3"],
                    "changeAmount": item["f4"],
                    "volume": item["f5"],
                    "turnover": item["f6"],
                    "amplitude": item["f7"],
                    "turnoverRate": item["f8"],
                    "peTTM": item["f9"],
                    "volumeRatio": item["f10"],
                    "stockCode": item["f12"],
                    "marketCode": item["f13"],
                    "stockName": item["f14"],
                    "dayHigh": item["f15"],
                    "dayLow": item["f16"],
                    "openPrice": item["f17"],
                    "closePrev": item["f18"],
                    "totalMarketCap": item["f20"],
                    "floatMarketCap": item["f21"],
                    "pbRatio": item["f23"],
                    "listingDate": item["f26"],
                    "totalShares": item["f38"],
                    "floatShares": item["f39"],
                })
                for item in data["data"]["diff"]
            ]


async def bulk_insert(buffer: list, batch_size: int = 1000):
    try:
        await RealQuote.bulk_create(buffer, batch_size=batch_size, on_conflict=["tradeDate", "stockCode"], 
                update_fields=["latestPrice", "changePercent", "changeAmount", "volume", "turnover", "amplitude", 
                    "turnoverRate", "peTTM", "volumeRatio","dayHigh", "dayLow", "totalMarketCap", "floatMarketCap", "pbRatio"])
    except InterruptedError as e:
        print(f"插入时发生冲突：{e}")


async def main(config: Config):

    await init_db(config)

    async with aiohttp.ClientSession() as session:
        first = await fetch_page(session, asyncio.Semaphore(1), 1)
        total = int((await (await session.get(URL, params={**PARAMS, "pn": 1}, headers=HEADERS)).json())["data"]["total"])
        pages = math.ceil(total / PAGE_SIZE)
        print(f"总记录 {total} 条，{pages} 页")

        sem   = asyncio.Semaphore(CONC)
        tasks = [fetch_page(session, sem, p) for p in range(1, pages + 1)]

        buffer = []
        for fut in asyncio.as_completed(tasks):
            rows = await fut
            buffer.extend(rows)
            if len(buffer) >= BATCH:
                await bulk_insert(buffer, batch_size=BATCH)
                buffer.clear()
        if buffer:
            await bulk_insert(buffer, batch_size=BATCH)

    await close_db(config)

    print("✅ 边拉边插完成，内存峰值 < 1000 条")

if __name__ == "__main__":
    config = Config()
    config.target_date = date.today()
    config.update_paths()

    asyncio.run(main(config))
