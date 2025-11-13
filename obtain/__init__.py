from dataclasses import dataclass
from datetime import date
from pathlib import Path
from tortoise import Tortoise
from config import Config


async def init_db(config: Config):
    if config.inited_db is False:
        await Tortoise.init(
            db_url=f"sqlite://{config.db_path}",
            modules={"models": ["models"]}
        )
        await Tortoise.generate_schemas()


async def close_db(config: Config):
    if config.inited_db is False:
        await Tortoise.close_connections()

