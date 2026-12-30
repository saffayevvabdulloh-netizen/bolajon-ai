import asyncio

from aiogram import Bot, Dispatcher
from django.conf import settings

from .handlers import router


async def start_bot():
    token = settings.TELEGRAM_BOT_TOKEN
    if not token:
        raise RuntimeError("TELEGRAM_BOT_TOKEN is not set (backend/.env)")
    bot = Bot(token=token)
    dp = Dispatcher()
    dp.include_router(router)
    print("🤖 Telegram bot started")
    await dp.start_polling(bot, handle_signals=False)


if __name__ == "__main__":
    asyncio.run(start_bot())
