import asyncio
import json
import time
from datetime import date, timedelta
from dataclasses import dataclass
from pathlib import Path
import aiofiles
from tortoise import Tortoise, fields, run_async
from tortoise.query_utils import Prefetch
from models import FscjBigDetail
from obtain import Config, init_db, close_db


# 批量插入
async def insert_data_batch(config: Config, data: list):
    await FscjBigDetail.bulk_create(
        [FscjBigDetail(**item) for item in data],
        batch_size=config.batch_size,
        on_conflict=["stockCode", "tradeDate", "tradeTime"],
        update_fields=["bs", "price", "volume", "amount"]
    )


async def process_one(
    stem: str, old_start: int, sem: asyncio.Semaphore, config: Config
) -> tuple[str, int, list]:
    async with sem:
        json_path = config.fs_path / f"{stem}.json"

        async with aiofiles.open(json_path, "r", encoding="utf-8") as f:
            data = json.loads(await f.read())

        market, code = stem.split('.')
        name = data.get("data", {}).get("n")
        records = data.get("data", {}).get("data")
        end_idx = data.get("data", {}).get("tc")
        if end_idx is None:
            return stem, 0, []

        if old_start == end_idx:
            return stem, end_idx, []

        if old_start > end_idx:
            old_start = 0

        slice_part = records[old_start:end_idx]

        filtered = [
            {
                "marketCode": market,
                "stockCode": code,
                "stockName": name,
                "tradeDate": config.target_date,
                "tradeTime":  f'{r["t"]:06d}',
                "bs": r["bs"],
                "price": f'{r["p"]/1000:.2f}',
                "volume": int(r["v"]),
                "amount": int(r["p"] * r["v"] / 10)
            }
            for r in slice_part if r["p"] * r["v"] > config.amount_threshold * 10
        ]

        return stem, end_idx, filtered

async def main(config: Config):
    if config.tc_path.exists():
        async with aiofiles.open(config.tc_path, "r", encoding="utf-8") as f:
            old_map = json.loads(await f.read())
    else:
        old_map = {}

    json_files = list(config.fs_path.glob("*.json"))
    print(config.fs_path)
    stems = [p.stem for p in json_files]

    sem = asyncio.Semaphore(config.parallel)
    tasks = [
        process_one(stem, old_map.get(stem, 0), sem, config) for stem in stems
    ]

    results = await asyncio.gather(*tasks)

    new_map = {}
    all_filtered_data = []
    for stem, end_idx, filtered_data in results:
        new_map[stem] = end_idx
        all_filtered_data.extend(filtered_data)

    await init_db(config)
    for i in range(0, len(all_filtered_data), config.batch_size):
        batch = all_filtered_data[i:i + config.batch_size]
        await insert_data_batch(config, batch)
    await close_db(config)

    async with aiofiles.open(config.tc_path, "w", encoding="utf-8") as f:
        await f.write(json.dumps(new_map, indent=2, ensure_ascii=False))

    print(f"全部完成，共处理 {len(results)} 个文件，tc.json 已更新。")

if __name__ == "__main__":
    config = Config()
    config.target_date = date.today()
    config.update_paths()

    run_async(main(config))
