import asyncio
import sys

async def main():
    try:
        from aiogram import Bot
        
        # ВАШ ТОКЕН - обязательно в кавычках!
        BOT_TOKEN = "8048586699:AAGYKf3XiPqjbkmFvi6SxKdkv2nZIrIHiNs"
        
        print("🔄 Проверяем токен...")
        bot = Bot(token=BOT_TOKEN)
        
        print("🔄 Получаем информацию о боте...")
        me = await bot.get_me()
        print(f"✅ Бот работает!")
        print(f"✅ Имя: {me.first_name}")
        print(f"✅ Username: @{me.username}")
        print(f"✅ ID: {me.id}")
        
        print("🔄 Проверяем сообщения...")
        updates = await bot.get_updates()
        print(f"✅ Найдено сообщений: {len(updates)}")
        
        if updates:
            chat_id = updates[-1].message.chat.id
            print(f"✅ Ваш chat_id: {chat_id}")
        else:
            print("ℹ️  Напишите боту любое сообщение в Telegram и запустите скрипт снова")
        
        await bot.session.close()
        print("✅ Тест завершен успешно!")
        
    except Exception as e:
        print(f"❌ Ошибка: {e}")
        print("❌ Проверьте токен и интернет-соединение")
    
    input("Нажмите Enter для выхода...")

if __name__ == "__main__":
    asyncio.run(main())