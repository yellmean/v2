import aiohttp
import asyncio
import time
from datetime import datetime, date
from tortoise import Tortoise
from models import Calendar
from obtain import Config, init_db, close_db

URL = "https://www.szse.cn/api/report/exchange/onepersistenthour/monthList"
HEADERS = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/114.0.0.0 Safari/537.36",
    "Referer": "https://www.szse.cn/marketServices/tradingCalendar/",
    "Accept": "application/json, text/plain, */*",
    "X-Requested-With": "XMLHttpRequest"
}


async def fetch_month(session, sem, month):
    async with sem:
        async with session.get(URL, params={"month": month}, headers=HEADERS) as resp:
            data = await resp.json(content_type=None)
            return [
                Calendar(**item)
                for item in data["data"]
            ]


async def bulk_insert(buffer: list, batch_size: int = 500):
    try:
        await Calendar.bulk_create(buffer, batch_size=batch_size, on_conflict=["jyrq"], update_fields=["zrxh", "jybz"])
    except InterruptedError as e:
        print(f"插入时发生冲突：{e}")


async def main(config: Config):
    await init_db(config)

    # 生成2025-01到2025-12的所有月份（格式：YYYY-MM）
    months = [
      f"{year}-{month:02d}"
      for year in range(2025, 2026)  # 年份范围：2025
      for month in range(1, 13)      # 月份范围：1-12
    ]

    async with aiohttp.ClientSession() as session:

        sem   = asyncio.Semaphore(config.parallel)
        tasks = [fetch_month(session, sem, m) for m in months]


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


async def check_trade_day(config: Config, target_date: date):
    await init_db(config)
    row = await Calendar.filter(jyrq=target_date).first()
    await close_db(config)
    if row and row.jybz == "1":
        return True
    return False


if __name__ == "__main__":
    config = Config()
    # config.target_date = date.today()
    # config.update_paths()
    # asyncio.run(main(config))

    mark = asyncio.run(check_trade_day(config, date.today()))
    print(mark)
