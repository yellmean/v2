import argparse
import asyncio
import json
import os
import time
from pathlib import Path
from datetime import date, timedelta
import aiofiles
import aiohttp
from tqdm.asyncio import tqdm_asyncio  # 进度条

from models import RealQuote
from obtain import Config, init_db, close_db

BASE_URL = "http://push2ex.eastmoney.com/getStockFenShi"
HEADERS = {
    "User-Agent": (
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
        "AppleWebKit/537.36 (KHTML, like Gecko) "
        "Chrome/124.0.0.0 Safari/537.36"
    ),
    "Accept": (
        "text/html,application/xhtml+xml,application/xml;q=0.9,"
        "image/avif,image/webp,image/apng,*/*;q=0.8,"
        "application/signed-exchange;v=b3;q=0.7"
    ),
    "Accept-Language": "zh-CN,zh;q=0.9,en;q=0.8",
    "Accept-Encoding": "gzip, deflate",
    "Cache-Control": "no-cache",
    "Pragma": "no-cache",
    "Referer": "https://quote.eastmoney.com/ ",
}

async def fetch_and_write(session: aiohttp.ClientSession, code: str, market: str, sem: asyncio.Semaphore, config):
    """真正抓取函数，边下载边写入文件"""
    params = {
        "pagesize": 1000000,
        "ut": "7eea3edcaed734bea9cbfc24409ed989",
        "dpt": "wzfscj",
        "pageindex": 0,
        "id": f"{market}.{code}",
        "sort": 1,
        "ft": 1,
        "code": code,
        "market": market,
        "date": date.today().strftime("%Y%m%d"),
        "_": int(time.time() * 1000),
    }
    file_path = Path(config.fs_path) / f"{market}.{code}.json"
    async with sem:
        for attempt in range(3):  # 最多重试3次
            try:
                async with session.get(BASE_URL, params=params, timeout=10) as resp:
                    resp.raise_for_status()  # 检查响应状态
                    async with aiofiles.open(file_path, "w", encoding="utf-8") as f:
                        while True:
                            chunk = await resp.content.read(8192)  # 每次读取1KB
                            if not chunk:
                                break
                            await f.write(chunk.decode('utf-8'))  # 写入文件
                    return market, code, "success"
            except Exception as e:
                print(f"Error fetching {market}.{code} (attempt {attempt + 1}/3): {e}")
                if attempt == 2:  # 如果是最后一次尝试，记录错误
                    async with aiofiles.open(file_path, "w", encoding="utf-8") as f:
                        await f.write(f"{{\"error\":\"{e}\"}}")
                    return market, code, f"{{\"error\":\"{e}\"}}"

async def download_all(stocks, parallel, config):
    """调度所有任务"""
    sem = asyncio.Semaphore(parallel) if parallel else asyncio.Semaphore(10)
    async with aiohttp.ClientSession(
        connector=aiohttp.TCPConnector(limit=0, ttl_dns_cache=300),
        headers=HEADERS,
    ) as session:
        tasks = [fetch_and_write(session, s.stockCode, s.marketCode, sem, config) for s in stocks]
        results = []
        # 使用 tqdm 显示进度
        for fut in tqdm_asyncio.as_completed(tasks, total=len(tasks)):
            results.append(await fut)
        return results

async def get_stocks(config: Config):
    await init_db(config)
    # config.target_date = date.today() - timedelta(days=4)
    latest_quote = await RealQuote.all().order_by("-tradeDate").first()
    config.target_date = latest_quote.tradeDate if latest_quote else date.today()
    stocks = await RealQuote.filter(tradeDate=config.target_date).all()
    await close_db(config)
    return stocks

async def main(config: Config):
    Path(config.fs_path).mkdir(parents=True, exist_ok=True)

    stocks = await get_stocks(config)

    results = await download_all(stocks, config.parallel, config)

    print("全部完成 ✅")

if __name__ == "__main__":
    config = Config()
    config.target_date = date.today() - timedelta(days=3)
    config.fs_path = Path("data/fs") / config.target_date.strftime("%Y-%m-%d")

    asyncio.run(main(config))
