import asyncio
import os
import sys
from telethon import TelegramClient
from telethon.sessions import StringSession
import pytz
from datetime import datetime

def should_send_notification():
    nha_trang_tz = pytz.timezone('Asia/Ho_Chi_Minh')
    current_time = datetime.now(nha_trang_tz)
    return not (current_time.hour >= 0 and current_time.hour < 7)

# Ключевые фразы для отслеживания
KEY_PHRASES = [
    "Открываем позицию",
    "Фиксируем прибыль", 
    "Закрылись по стопу"
]

api_id = os.getenv('API_ID')
api_hash = os.getenv('API_HASH')
bot_token = os.getenv('BOT_TOKEN')
phone = os.getenv('PHONE')
CHANNEL_ID = os.getenv('CHANNEL_ID')
TOPIC_ID = os.getenv('TOPIC_ID')
CHAT_ID = os.getenv('CHAT_ID')
user_session = os.getenv('USER_SESSION')

if not all([api_id, api_hash, bot_token, phone, CHANNEL_ID, TOPIC_ID, CHAT_ID, user_session]):
    print("❌ Не все переменные окружения установлены (нужен USER_SESSION)")
    exit(1)

api_id = int(api_id)
CHANNEL_ID = int(CHANNEL_ID)
TOPIC_ID = int(TOPIC_ID)
CHAT_ID = int(CHAT_ID)

async def monitor_topic():
    user_client = TelegramClient(StringSession(user_session), api_id, api_hash)
    bot_client = TelegramClient(StringSession(), api_id, api_hash)
    
    try:
        await user_client.connect()
        if not await user_client.is_user_authorized():
            raise RuntimeError("USER_SESSION is invalid or unauthorized")

        await bot_client.start(bot_token=bot_token)
        
        channel = await user_client.get_entity(CHANNEL_ID)
        
        print(f"📊 Мониторю канал: {channel.title}")
        print(f"🎯 Топик ID: {TOPIC_ID}")
        print(f"🔍 Ключевые фразы: {KEY_PHRASES}")

        last_id = 0
        first_run = True
        message_cache = {}  # Кэш проверенных сообщений

        print("🚀 Начинаю мониторинг...")

        while True:
            try:
                messages = await user_client.get_messages(channel, limit=100)
                
                signal_messages = []
                found_ids = []
                
                for msg in messages:
                    # Пропускаем сообщения без текста
                    if not msg.text:
                        continue
                    
                    # Проверяем наличие ключевых фраз
                    is_signal = any(phrase in msg.text for phrase in KEY_PHRASES)
                    
                    sys.stdout.write(f"MSG {msg.id}: signal={is_signal}, text_preview={msg.text[:60]}...\n")
                    sys.stdout.flush()
                    
                    if is_signal:
                        signal_messages.append(msg)
                        found_ids.append(msg.id)
                
                # Логируем найденные сигналы
                if found_ids:
                    sys.stdout.write(f"📢 НАЙДЕНЫ СИГНАЛЫ: {found_ids}\n")
                    sys.stdout.flush()
                
                if signal_messages:
                    newest_msg = max(signal_messages, key=lambda x: x.id)
                    
                    # Проверяем, не было ли уже отправлено это сообщение
                    if newest_msg.id in message_cache:
                        sys.stdout.write(f"⏭️  Пропускаем (уже было): {newest_msg.id}\n")
                        sys.stdout.flush()
                    elif first_run:
                        sys.stdout.write(f"📌 Первый запуск, last_id={newest_msg.id}\n")
                        sys.stdout.flush()
                        last_id = newest_msg.id
                        first_run = False
                        message_cache[newest_msg.id] = True
                    elif newest_msg.id > last_id:
                        sys.stdout.write(f"🎯 НОВЫЙ СИГНАЛ ID: {newest_msg.id}, Текст: {newest_msg.text[:100]}...\n")
                        sys.stdout.flush()
                        
                        if should_send_notification():
                            try:
                                # Формируем короткое уведомление
                                preview = newest_msg.text[:200] + "..." if len(newest_msg.text) > 200 else newest_msg.text
                                message_text = f"🔔 Торговый сигнал:\n\n{preview}"
                                
                                await bot_client.send_message(
                                    CHAT_ID,
                                    message_text
                                )
                                sys.stdout.write(f"✅ ОТПРАВЛЕНО В {CHAT_ID}: ID {newest_msg.id}\n")
                                sys.stdout.flush()
                            except Exception as e:
                                sys.stderr.write(f"❌ ОШИБКА ОТПРАВКИ: {e}\n")
                                sys.stderr.flush()
                        else:
                            sys.stdout.write(f"⏸️  Тихий час, пропускаем: {newest_msg.id}\n")
                            sys.stdout.flush()
                        
                        last_id = newest_msg.id
                        message_cache[newest_msg.id] = True
                        
                        # Очищаем старые записи из кэша
                        if len(message_cache) > 50:
                            old_ids = sorted(message_cache.keys())[:10]
                            for old_id in old_ids:
                                del message_cache[old_id]
                
                await asyncio.sleep(15)
                
            except Exception as e:
                sys.stderr.write(f"🚫 ОШИБКА: {e}\n")
                sys.stderr.flush()
                await asyncio.sleep(30)
                
    except Exception as e:
        sys.stderr.write(f"💀 КРИТИЧЕСКАЯ ОШИБКА: {e}\n")
        sys.stderr.flush()
        raise
    finally:
        await user_client.disconnect()
        await bot_client.disconnect()

async def main():
    while True:
        try:
            await monitor_topic()
        except KeyboardInterrupt:
            print("Завершение работы...")
            break
        except Exception as e:
            sys.stderr.write(f"🔄 ПЕРЕЗАПУСК: {e}\n")
            sys.stderr.flush()
            await asyncio.sleep(10)

if __name__ == "__main__":
    asyncio.run(main())
