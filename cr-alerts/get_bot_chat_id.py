# get_bot_chat_id.py
from telethon import TelegramClient
import asyncio

async def main():
    bot = TelegramClient('bot_session', 30010211, '3b957e890a41aa5f6861fb94d0956673')
    await bot.start(bot_token='7747225012:AAH_V5QFebYbF2ia6Mg309myh86HxPdAJwE')
    
    # Найти диалог с самим собой (чат с ботом)
    async for dialog in bot.iter_dialogs():
        if dialog.is_user and not dialog.entity.bot:
            continue
        if dialog.name == "CryptoProfit Bot Signal":
            print(f"ID чата с ботом: {dialog.id}")
            break
    
    await bot.disconnect()

asyncio.run(main())