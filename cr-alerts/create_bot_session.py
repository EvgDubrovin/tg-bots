from telethon import TelegramClient
import asyncio

async def main():
    bot = TelegramClient('bot_session', 30010211, '3b957e890a41aa5f6861fb94d0956673')
    await bot.start(bot_token='7747225012:AAH_V5QFebYbF2ia6Mg309myh86HxPdAJwE')
    print("✅ Бот сессия создана!")
    await bot.disconnect()

asyncio.run(main())