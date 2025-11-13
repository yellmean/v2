import asyncio
import json
import time
from dataclasses import dataclass
from pathlib import Path
from datetime import datetime, date, timedelta
from tortoise import Tortoise, fields, run_async
from models import FscjBigDetail, FscjBigSummary
from obtain import Config, init_db, close_db


async def summary_and_save(config: Config):
    # 查询当天的明细数据并汇总
    details = await FscjBigDetail.filter(tradeDate=config.target_date).all()
    summary_data = {}

    for detail in details:
        key = (detail.stockCode, detail.tradeDate)
        if key not in summary_data:
            summary_data[key] = {
                "market": detail.marketCode,
                "code": detail.stockCode,
                "name": detail.stockName,
                "trade_date": config.target_date,
                "buy_times": 0,
                "buy_total_amount": 0,
                "buy_total_volume": 0,
                "sell_times": 0,
                "sell_total_amount": 0,
                "sell_total_volume": 0,
            }
        if detail.bs == 2:  # 买入
            summary_data[key]["buy_times"] += 1
            summary_data[key]["buy_total_amount"] += detail.amount
            summary_data[key]["buy_total_volume"] += detail.volume
        elif detail.bs == 1:  # 卖出
            summary_data[key]["sell_times"] += 1
            summary_data[key]["sell_total_amount"] += detail.amount
            summary_data[key]["sell_total_volume"] += detail.volume

    # 计算汇总数据
    summary_list = []
    for key, data in summary_data.items():
        buy_avg_price = data["buy_total_amount"] / data["buy_total_volume"] / 100 if data["buy_total_volume"] else 0
        sell_avg_price = data["sell_total_amount"] / data["sell_total_volume"] / 100 if data["sell_total_volume"] else 0
        buy_real_amount = data["buy_total_amount"] - data["sell_total_amount"]
        buy_real_volume = data["buy_total_volume"] - data["sell_total_volume"]
        buy_real_price = buy_real_amount / buy_real_volume / 100 if buy_real_volume else 0

        summary_list.append(
            FscjBigSummary(
                marketCode=data["market"],
                stockCode=data["code"],
                stockName=data["name"],
                tradeDate=data["trade_date"],
                buyTimes=data["buy_times"],
                buyTotalAmount=data["buy_total_amount"],
                buyTotalVolume=data["buy_total_volume"],
                buyAvgPrice=buy_avg_price,
                sellTimes=data["sell_times"],
                sellTotalAmount=data["sell_total_amount"],
                sellTotalVolume=data["sell_total_volume"],
                sellAvgPrice=sell_avg_price,
                buyRealAmount=buy_real_amount,
                buyRealVolume=buy_real_volume,
                buyRealPrice=buy_real_price,
            )
        )

    # 批量插入汇总数据
    try:
        await FscjBigSummary.bulk_create(summary_list, batch_size=1000, on_conflict=["stockCode", "tradeDate"],
                update_fields=["buyTimes", "buyTotalAmount", "buyTotalVolume", "buyAvgPrice", 
                    "sellTimes", "sellTotalAmount", "sellTotalVolume", "sellAvgPrice",
                    "buyRealAmount", "buyRealVolume", "buyRealPrice"])
    except InterruptedError as e:
        print(f"插入时发生冲突：{e}")


async def main(config: Config):
    await init_db(config)
    await summary_and_save(config)
    await close_db(config)
    print(f"{config.target_date} 汇总完成")

if __name__ == "__main__":
    config = Config()
    config.target_date = date.today() - timedelta(days=1)
    config.update_paths()

    run_async(main(config))
