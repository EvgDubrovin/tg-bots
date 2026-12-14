from telethon import TelegramClient
import asyncio

async def main():
    client = TelegramClient('user_session', 30010211, '3b957e890a41aa5f6861fb94d0956673')
    
    # Телеграм сам запросит код в консоли
    await client.start(phone='+79250675488')
    
    print("✅ Сессия создана!")
    await client.disconnect()

asyncio.run(main())