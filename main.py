from create_bot import bot, dp
from routes.main import main_router
import logging
import asyncio
from db.engine import init_models, sessionmaker
from middlewares.DbSessionMiddleware import DbSessionMiddleware
from config import DB_URL


# asyncio.run(init_models())


async def main():

    dp.update.middleware(DbSessionMiddleware(session_pool=sessionmaker))
    dp.include_router(main_router)
    await dp.start_polling(bot)


if __name__ == "__main__":
    console_out = logging.StreamHandler()
    file_handler = logging.FileHandler("logs.log", encoding="utf8")
    formatter = logging.Formatter("\n%(asctime)s - %(levelname)s\n%(message)s")
    file_handler.setFormatter(formatter)
    logging.basicConfig(handlers=(file_handler, console_out), level=logging.INFO)
    asyncio.run(main())
