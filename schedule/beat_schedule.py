from celery.schedules import crontab

beat_schedule = {
    # 公司信息
    'crawl-all-companies(9:00|15:00)': {
        'task': 'task_company',
        'schedule': crontab(minute='0', hour='9,15', day_of_week='1-5'),
    },
    # 当日实时行情，9:15,15:15运行(高频率获取会被封IP)
    'crawl-realtime-quote(9:16|15:16)': {
        'task': 'task_quote_realtime',
        'schedule': crontab(minute='16', hour='9,15', day_of_week='1-5'),
    },
    # 分笔及大单统计，每5分钟一次
    'crawl-wzfscj(9:30-9:59)': {
        'task': 'task_bigfscj',
        'schedule': crontab(minute='25-59/3', hour='9', day_of_week='1-5'),
    },
    'crawl-wzfscj(11:00-11:30)': {
        'task': 'task_bigfscj',
        'schedule': crontab(minute='0-30/5', hour='11', day_of_week='1-5'),
    },
    'crawl-wzfscj(10:00-10:55|13:00-14:55)': {
        'task': 'task_bigfscj',
        'schedule': crontab(minute='0-59/5', hour='10,13,14', day_of_week='1-5'),
    },
    'crawl-wzfscj(15:00)': {
        'task': 'task_bigfscj',
        'schedule': crontab(minute='01', hour='15', day_of_week='1-5'),
    },
}

