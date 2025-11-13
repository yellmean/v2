import asyncio
import json
import os
import logging
from datetime import date
from pathlib import Path
from celery import chain, shared_task
from celery.signals import worker_process_init, worker_process_shutdown
from tortoise import Tortoise

from schedule import config
from schedule.celery_app import app, TORTOISE_ORM
from obtain.calendar import check_trade_day
from obtain.company import main as company
from obtain.quote_realtime import main as quote_realtime
from obtain.wzfscj import main as wzfscj
from obtain.bigfscj_detail import main as bigfscj_detail
from obtain.bigfscj_summary import main as bigfscj_summary

logger = logging.getLogger(__name__)

_loop = None

@worker_process_init.connect
def init_tortoise_process(**_):
    global _loop
    _loop = asyncio.new_event_loop()
    asyncio.set_event_loop(_loop)
    _loop.run_until_complete(Tortoise.init(config=TORTOISE_ORM))

@worker_process_shutdown.connect
def close_tortoise_process(**_):
    global _loop
    if _loop and not _loop.is_closed():
        _loop.run_until_complete(Tortoise.close_connections())
        _loop.close()


@app.task(bind=True, max_retries=3, default_retry_delay=60*5, name="task_company")
def task_company(self):
    config.target_date = date.today()
    config.update_paths()
    _loop.run_until_complete(company(config))

@app.task(bind=True, max_retries=3, default_retry_delay=60*5, name="task_quote_realtime")
def task_quote_realtime(self):
    config.is_trading_day = asyncio.run(check_trade_day(config, date.today()))
    if not config.is_trading_day:
        return
    config.target_date = date.today()
    config.update_paths()
    _loop.run_until_complete(quote_realtime(config))

@app.task(bind=True, max_retries=3, default_retry_delay=60*5, name="task_wzfscj")
def task_wzfscj(self):
    config.target_date = date.today()
    config.update_paths()
    _loop.run_until_complete(wzfscj(config))

@app.task(bind=True, max_retries=3, default_retry_delay=60*5, name="task_bigfscj_detail")
def task_bigfscj_detail(self):
    # asyncio.run(bigfscj_detail())
    config.target_date = date.today()
    config.update_paths()
    _loop.run_until_complete(bigfscj_detail(config))

@app.task(bind=True, max_retries=3, default_retry_delay=60*5, name="task_bigfscj_summary")
def task_bigfscj_summary(self):
    config.target_date = date.today()
    config.update_paths()
    # asyncio.run(bigfscj_summary())
    _loop.run_until_complete(bigfscj_summary(config))

@shared_task(bind=True, max_retries=3, default_retry_delay=60*5, name="task_bigfscj")
def task_bigfscj(self):
    config.is_trading_day = asyncio.run(check_trade_day(config, date.today()))
    if not config.is_trading_day:
        return
    return chain(
        task_wzfscj.si(),
        task_bigfscj_detail.si(),
        task_bigfscj_summary.si(),
    ).apply_async()

