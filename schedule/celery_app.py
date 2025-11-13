from celery import Celery
from celery.schedules import crontab
from celery.signals import worker_process_init, worker_process_shutdown
from tortoise import Tortoise

from schedule.beat_schedule import beat_schedule
from config import config

app = Celery(
    'stock_crawler',
    broker='redis://127.0.0.1:6379/10',
    backend='redis://127.0.0.1:6379/11',
    include=['schedule.tasks']
)

# 时区一定要设
app.conf.update(
    beat_schedule_filename='run/celerybeat-schedule',
    timezone='Asia/Shanghai',
    enable_utc=False,
    beat_schedule=beat_schedule,
    result_expires=3600,      # 结果 1h 后自动清理
    task_serializer='json',
    accept_content=['json'],
    result_serializer='json',
    worker_prefetch_multiplier=1,
)

TORTOISE_ORM = {
    "connections": {"default": f"sqlite://{config.db_path}"},
    "apps": {"models": {"models": ["models"]}},
}

