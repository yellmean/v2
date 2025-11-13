import sys
import asyncio, aiohttp, math
from pathlib import Path
from datetime import date
from tortoise import Tortoise
from models import Company
from obtain import Config, init_db, close_db


URL       = "https://data.eastmoney.com/dataapi/search/company"
PARAMS = {
    "st": "CHANGE_PERCENT", 
    "sr": -1,
    "ps": 100, 
    "p": 1, 
    "mainPoint": "ALL"
}

HEADERS = {
    "Accept": "*/*",
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
                  "AppleWebKit/537.36 (KHTML, like Gecko) "
                  "Chrome/139.0.0.0 Safari/537.36",
}


async def fetch_page(session, sem, page):
    async with sem:
        async with session.get(URL, params={**PARAMS, "p": page}, headers=HEADERS) as resp:
            data = await resp.json(content_type=None)
            return [
                Company(**item)
                for item in data["result"]["companyInfo"]
            ]


async def bulk_insert(buffer: list, batch_size: int = 500):
    try:
        await Company.bulk_create(buffer, batch_size=batch_size, on_conflict=["companyCode"],
                update_fields=["bk", "bkOriginal", "close", "coreTheme", "circulationCapital", "circulationValue", "totalMarketValue",
                    "pb", "pe", "totalCapital", "businessProducts", "changePercent"])
    except InterruptedError as e:
        print(f"插入时发生冲突：{e}")


async def main(config: Config):
    await init_db(config)

    async with aiohttp.ClientSession() as session:
        first = await fetch_page(session, asyncio.Semaphore(1), 1)
        total = int((await (await session.get(URL, params={**PARAMS, "p": 1}, headers=HEADERS)).json())["hitsTotal"])
        pages = math.ceil(total / 100)
        print(f"总记录 {total} 条，{pages} 页")

        sem   = asyncio.Semaphore(config.parallel)
        tasks = [fetch_page(session, sem, p) for p in range(1, pages + 1)]

        buffer = []
        for fut in asyncio.as_completed(tasks):
            rows = await fut
            buffer.extend(rows)
            if len(buffer) >= config.batch_size:
                await bulk_insert(buffer, batch_size=config.batch_size)
                buffer.clear()
        if buffer:
            await bulk_insert(buffer, batch_size=config.batch_size)

    await close_db(config)

    print(f"✅ 边拉边插完成，内存峰值 < {config.batch_size} 条")

if __name__ == "__main__":
    config = Config()
    config.target_date = date.today()
    config.update_paths()

    asyncio.run(main(config))
