import logging
import asyncio
import json
import os
from aiogram import Bot, Dispatcher, types, F
from aiogram.filters import Command
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup
from aiogram.types import ReplyKeyboardMarkup, KeyboardButton, ReplyKeyboardRemove, InlineKeyboardMarkup, InlineKeyboardButton
from aiogram.utils.keyboard import ReplyKeyboardBuilder, InlineKeyboardBuilder
from datetime import datetime

# Настройка логирования
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Состояния бота для заказов
class OrderStates(StatesGroup):
    SELECT_PRODUCT = State()
    NICKNAME = State()
    USERNAME = State()
    COMMENT = State()

# Состояния бота для админки (добавление товаров)
class AdminStates(StatesGroup):
    CATEGORY = State()
    SUBCATEGORY = State()
    NAME = State()
    DESCRIPTION = State()
    PRICE = State()
    CONFIRM = State()

# Ваши данные
BOT_TOKEN = "8048586699:AAGYKf3XiPqjbkmFvi6SxKdkv2nZIrIHiNs"
ADMIN_CHAT_ID = 1248493392
CHANNEL_URL = "https://t.me/scmarkets"

# Файл для хранения товаров
ITEMS_FILE = "items.json"

# Инициализация бота и диспетчера
bot = Bot(token=BOT_TOKEN)
dp = Dispatcher()

# Загрузка товаров из файла
def load_items():
    if os.path.exists(ITEMS_FILE):
        try:
            with open(ITEMS_FILE, 'r', encoding='utf-8') as f:
                return json.load(f)
        except Exception as e:
            logger.error(f"Ошибка загрузки товаров: {e}")
            return {}
    return {}

# Сохранение товаров в файл
def save_items(items):
    try:
        with open(ITEMS_FILE, 'w', encoding='utf-8') as f:
            json.dump(items, f, ensure_ascii=False, indent=2)
        return True
    except Exception as e:
        logger.error(f"Ошибка сохранения товаров: {e}")
        return False

# Проверка является ли пользователь админом
def is_admin(chat_id):
    return chat_id == ADMIN_CHAT_ID

# Клавиатуры для пользователей
def get_main_keyboard():
    keyboard = ReplyKeyboardBuilder()
    keyboard.add(KeyboardButton(text="📦 Каталог товаров"))
    keyboard.add(KeyboardButton(text="🛒 Сделать заказ"))
    keyboard.add(KeyboardButton(text="📢 Подписаться на канал"))
    keyboard.adjust(2, 1)
    return keyboard.as_markup(resize_keyboard=True)

def get_categories_keyboard():
    keyboard = ReplyKeyboardBuilder()
    keyboard.add(KeyboardButton(text="Валюта"))
    keyboard.add(KeyboardButton(text="Предметы"))
    keyboard.add(KeyboardButton(text="Аккаунты"))
    keyboard.add(KeyboardButton(text="Пропуск"))
    keyboard.add(KeyboardButton(text="Другое"))
    keyboard.adjust(2, 2, 1)
    return keyboard.as_markup(resize_keyboard=True)

def get_subcategories_keyboard():
    keyboard = ReplyKeyboardBuilder()
    subcategories = [
        "Оружие", "Броня", "Артефакты",
        "Рюкзаки и контейнеры", "Устройства", "Обвесы",
        "Кейсы", "Запчасти", "Инструменты", "Другое"
    ]
    for subcat in subcategories:
        keyboard.add(KeyboardButton(text=subcat))
    keyboard.adjust(3, 3, 2, 2)
    return keyboard.as_markup(resize_keyboard=True)

# Клавиатуры для админки
def get_admin_keyboard():
    keyboard = ReplyKeyboardBuilder()
    keyboard.add(KeyboardButton(text="➕ Добавить товар"))
    keyboard.add(KeyboardButton(text="📦 Просмотреть товары"))
    keyboard.add(KeyboardButton(text="🗑️ Удалить товар"))
    keyboard.add(KeyboardButton(text="🚪 Выйти из админки"))
    keyboard.adjust(2, 2)
    return keyboard.as_markup(resize_keyboard=True)

def get_admin_categories_keyboard():
    keyboard = ReplyKeyboardBuilder()
    keyboard.add(KeyboardButton(text="Валюта"))
    keyboard.add(KeyboardButton(text="Предметы"))
    keyboard.add(KeyboardButton(text="Аккаунты"))
    keyboard.add(KeyboardButton(text="Пропуск"))
    keyboard.add(KeyboardButton(text="Другое"))
    keyboard.adjust(2, 2, 1)
    return keyboard.as_markup(resize_keyboard=True)

def get_admin_subcategories_keyboard():
    keyboard = ReplyKeyboardBuilder()
    subcategories = [
        "Оружие", "Броня", "Артефакты",
        "Рюкзаки и контейнеры", "Устройства", "Обвесы",
        "Кейсы", "Запчасти", "Инструменты", "Другое"
    ]
    for subcat in subcategories:
        keyboard.add(KeyboardButton(text=subcat))
    keyboard.adjust(3, 3, 2, 2)
    return keyboard.as_markup(resize_keyboard=True)

# Клавиатура для подписки на канал
def get_channel_keyboard():
    keyboard = InlineKeyboardBuilder()
    keyboard.add(InlineKeyboardButton(text="📢 Подписаться на канал", url=CHANNEL_URL))
    return keyboard.as_markup()

# Обработчики команд для пользователей
@dp.message(Command("start"))
async def cmd_start(message: types.Message, state: FSMContext):
    await state.clear()
    
    if is_admin(message.chat.id):
        await message.answer(
            "👑 Добро пожаловать в панель управления SC Market!",
            reply_markup=get_admin_keyboard()
        )
    else:
        await message.answer(
            "🛒 Добро пожаловать в SC Market!\n\n"
            "📢 Обязательно подпишитесь на наш канал, чтобы быть в курсе всех акций и новостей!",
            reply_markup=get_main_keyboard()
        )

# Команда для админки
@dp.message(Command("admin"))
async def cmd_admin(message: types.Message, state: FSMContext):
    await state.clear()
    
    if is_admin(message.chat.id):
        await message.answer(
            "👑 Панель управления SC Market",
            reply_markup=get_admin_keyboard()
        )
    else:
        await message.answer("❌ У вас нет прав доступа к этой команде.")

# Обработчик кнопки подписки на канал
@dp.message(F.text == "📢 Подписаться на канал")
async def show_channel_subscription(message: types.Message):
    await message.answer(
        "📢 Подпишитесь на наш канал, чтобы быть в курсе всех акций и новостей!",
        reply_markup=get_channel_keyboard()
    )

@dp.message(F.text == "📦 Каталог товаров")
async def show_catalog(message: types.Message):
    items = load_items()
    if not items:
        await message.answer("📭 Каталог товаров пуст.")
        return
    
    # Создаем инлайн-клавиатуру с категориями
    keyboard = InlineKeyboardBuilder()
    for category in items.keys():
        keyboard.add(InlineKeyboardButton(text=category, callback_data=f"catalog_{category}"))
    keyboard.adjust(2)
    
    await message.answer("📂 Выберите категорию:", reply_markup=keyboard.as_markup())

@dp.message(F.text == "🛒 Сделать заказ")
async def start_order(message: types.Message, state: FSMContext):
    items = load_items()
    if not items:
        await message.answer("📭 В магазине пока нет товаров для заказа.")
        return
    
    # Создаем инлайн-клавиатуру с товарами
    keyboard = InlineKeyboardBuilder()
    for category, category_items in items.items():
        for item in category_items:
            # Ограничиваем длину текста кнопки
            button_text = f"{item['name']} - {item['price']} руб."
            if len(button_text) > 40:
                button_text = button_text[:37] + "..."
            
            keyboard.add(InlineKeyboardButton(
                text=button_text, 
                callback_data=f"order_{category}_{item['name'].replace(' ', '_')}"
            ))
    keyboard.adjust(1)
    
    await message.answer("🛍️ Выберите товар для заказа:", reply_markup=keyboard.as_markup())
    await state.set_state(OrderStates.SELECT_PRODUCT)

@dp.callback_query(F.data.startswith("catalog_"))
async def show_category_items(callback: types.CallbackQuery):
    category = callback.data.split("_")[1]
    items = load_items()
    
    if category not in items or not items[category]:
        await callback.message.answer(f"📭 В категории '{category}' пока нет товаров.")
        await callback.answer()
        return
    
    category_items = items[category]
    response = f"📦 Товары в категории '{category}':\n\n"
    
    for i, item in enumerate(category_items, 1):
        response += f"{i}. {item['name']}\n"
        response += f"   📝 Описание: {item['description']}\n"
        response += f"   💰 Цена: {item['price']} руб.\n"
        if 'subcategory' in item and item['subcategory']:
            response += f"   📁 Подкатегория: {item['subcategory']}\n"
        response += "\n"
    
    await callback.message.answer(response)
    await callback.answer()

@dp.callback_query(F.data.startswith("order_"))
async def select_product(callback: types.CallbackQuery, state: FSMContext):
    if await state.get_state() != OrderStates.SELECT_PRODUCT:
        await callback.answer("❌ Сначала начните заказ через меню")
        return
        
    data_parts = callback.data.split("_")
    if len(data_parts) < 3:
        await callback.answer("❌ Ошибка выбора товара")
        return
        
    category = data_parts[1]
    product_name = " ".join(data_parts[2:])  # Восстанавливаем пробелы
    
    await state.update_data(category=category, product_name=product_name)
    await state.set_state(OrderStates.NICKNAME)
    
    await callback.message.answer("👤 Введите ваш игровой никнейм:")
    await callback.answer()

# Обработчики для админки
@dp.message(F.text == "➕ Добавить товар")
async def admin_add_item(message: types.Message, state: FSMContext):
    if not is_admin(message.chat.id):
        await message.answer("❌ У вас нет прав доступа к этой команде.")
        return
    
    await state.set_state(AdminStates.CATEGORY)
    await message.answer(
        "📁 Выберите категорию для нового товара:",
        reply_markup=get_admin_categories_keyboard()
    )

@dp.message(F.text == "📦 Просмотреть товары")
async def admin_view_items(message: types.Message):
    if not is_admin(message.chat.id):
        await message.answer("❌ У вас нет прав доступа к этой команде.")
        return
    
    items = load_items()
    if not items:
        await message.answer("📭 В магазине пока нет товаров.")
        return
    
    response = "📦 Все товары в магазине:\n\n"
    for category, category_items in items.items():
        response += f"🏷️ {category}:\n"
        for i, item in enumerate(category_items, 1):
            response += f"  {i}. {item['name']} - {item['price']} руб.\n"
            if 'subcategory' in item and item['subcategory']:
                response += f"     📁 Подкатегория: {item['subcategory']}\n"
        response += "\n"
    
    # Разбиваем сообщение если слишком длинное
    if len(response) > 4000:
        parts = [response[i:i+4000] for i in range(0, len(response), 4000)]
        for part in parts:
            await message.answer(part)
    else:
        await message.answer(response)

@dp.message(F.text == "🗑️ Удалить товар")
async def admin_delete_item(message: types.Message):
    if not is_admin(message.chat.id):
        await message.answer("❌ У вас нет прав доступа к этой команде.")
        return
    
    items = load_items()
    if not items:
        await message.answer("📭 В магазине пока нет товаров для удаления.")
        return
    
    # Создаем инлайн-клавиатуру с товарами для удаления
    keyboard = InlineKeyboardBuilder()
    for category, category_items in items.items():
        for item in category_items:
            # Ограничиваем длину текста кнопки
            button_text = f"{category}: {item['name']}"
            if len(button_text) > 40:
                button_text = button_text[:37] + "..."
                
            keyboard.add(InlineKeyboardButton(
                text=button_text, 
                callback_data=f"delete_{category}_{item['name'].replace(' ', '_')}"
            ))
    keyboard.adjust(1)
    
    await message.answer("🗑️ Выберите товар для удаления:", reply_markup=keyboard.as_markup())

@dp.callback_query(F.data.startswith("delete_"))
async def delete_item(callback: types.CallbackQuery):
    if not is_admin(callback.message.chat.id):
        await callback.answer("❌ У вас нет прав доступа.")
        return
    
    data_parts = callback.data.split("_")
    if len(data_parts) < 3:
        await callback.answer("❌ Ошибка удаления товара")
        return
        
    category = data_parts[1]
    item_name = " ".join(data_parts[2:])  # Восстанавливаем пробелы
    
    items = load_items()
    
    if category in items:
        # Находим и удаляем товар
        items[category] = [item for item in items[category] if item['name'] != item_name]
        
        # Если категория пуста, удаляем ее
        if not items[category]:
            del items[category]
            
        if save_items(items):
            await callback.message.answer(f"✅ Товар '{item_name}' удален из категории '{category}'.")
        else:
            await callback.message.answer("❌ Ошибка при сохранении изменений.")
    else:
        await callback.message.answer("❌ Товар не найден.")
    
    await callback.answer()

@dp.message(F.text == "🚪 Выйти из админки")
async def admin_exit(message: types.Message, state: FSMContext):
    if not is_admin(message.chat.id):
        await message.answer("❌ У вас нет прав доступа к этой команде.")
        return
    
    await state.clear()
    await message.answer(
        "👋 Вы вышли из админ-панели.",
        reply_markup=get_main_keyboard()
    )

# Обработчики состояний для добавления товара
@dp.message(AdminStates.CATEGORY)
async def admin_process_category(message: types.Message, state: FSMContext):
    if message.text not in ["Валюта", "Предметы", "Аккаунты", "Пропуск", "Другое"]:
        await message.answer("❌ Пожалуйста, выберите категорию из предложенных:")
        return
        
    await state.update_data(category=message.text)
    
    if message.text == "Предметы":
        await state.set_state(AdminStates.SUBCATEGORY)
        await message.answer(
            "📂 Выберите подкатегорию:",
            reply_markup=get_admin_subcategories_keyboard()
        )
    else:
        await state.set_state(AdminStates.NAME)
        await message.answer("📝 Введите название товара:")

@dp.message(AdminStates.SUBCATEGORY)
async def admin_process_subcategory(message: types.Message, state: FSMContext):
    await state.update_data(subcategory=message.text)
    await state.set_state(AdminStates.NAME)
    await message.answer("📝 Введите название товара:")

@dp.message(AdminStates.NAME)
async def admin_process_name(message: types.Message, state: FSMContext):
    await state.update_data(name=message.text)
    await state.set_state(AdminStates.DESCRIPTION)
    await message.answer("📄 Введите описание товара:")

@dp.message(AdminStates.DESCRIPTION)
async def admin_process_description(message: types.Message, state: FSMContext):
    await state.update_data(description=message.text)
    await state.set_state(AdminStates.PRICE)
    await message.answer("💰 Введите цену товара (в рублях):")

@dp.message(AdminStates.PRICE)
async def admin_process_price(message: types.Message, state: FSMContext):
    try:
        price = int(message.text)
        if price <= 0:
            await message.answer("❌ Цена должна быть положительным числом. Введите цену еще раз:")
            return
            
        await state.update_data(price=price)
        await state.set_state(AdminStates.CONFIRM)
        
        data = await state.get_data()
        
        confirm_text = "✅ Проверьте данные товара:\n\n"
        confirm_text += f"📁 Категория: {data['category']}\n"
        if 'subcategory' in data:
            confirm_text += f"📂 Подкатегория: {data['subcategory']}\n"
        confirm_text += f"📝 Название: {data['name']}\n"
        confirm_text += f"📄 Описание: {data['description']}\n"
        confirm_text += f"💰 Цена: {data['price']} руб.\n\n"
        confirm_text += "Сохранить товар?"
        
        keyboard = ReplyKeyboardMarkup(
            keyboard=[
                [KeyboardButton(text="✅ Да"), KeyboardButton(text="❌ Нет")]
            ],
            resize_keyboard=True
        )
        
        await message.answer(confirm_text, reply_markup=keyboard)
    except ValueError:
        await message.answer("❌ Пожалуйста, введите корректную цену (число):")

@dp.message(AdminStates.CONFIRM)
async def admin_process_confirm(message: types.Message, state: FSMContext):
    if message.text not in ["✅ Да", "❌ Нет"]:
        await message.answer("❌ Пожалуйста, выберите '✅ Да' или '❌ Нет':")
        return
        
    if message.text == "✅ Да":
        data = await state.get_data()
        
        # Загружаем текущие товары
        items = load_items()
        
        # Создаем структуру товара
        item_data = {
            "name": data['name'],
            "description": data['description'],
            "price": data['price']
        }
        
        # Добавляем подкатегорию если есть
        if 'subcategory' in data:
            item_data['subcategory'] = data['subcategory']
        
        # Добавляем товар в категорию
        category = data['category']
        if category not in items:
            items[category] = []
        
        items[category].append(item_data)
        
        # Сохраняем товары
        if save_items(items):
            await message.answer(
                "✅ Товар успешно добавлен в магазин!",
                reply_markup=get_admin_keyboard()
            )
        else:
            await message.answer(
                "❌ Ошибка при сохранении товара!",
                reply_markup=get_admin_keyboard()
            )
    else:
        await message.answer(
            "❌ Добавление товара отменено.",
            reply_markup=get_admin_keyboard()
        )
    
    await state.clear()

# Обработчики состояний для заказов
@dp.message(OrderStates.NICKNAME)
async def process_nickname(message: types.Message, state: FSMContext):
    await state.update_data(nickname=message.text)
    await state.set_state(OrderStates.USERNAME)
    await message.answer("📱 Введите ваш Telegram username (например, @username):")

@dp.message(OrderStates.USERNAME)
async def process_username(message: types.Message, state: FSMContext):
    # Убираем @ если пользователь его ввел
    username = message.text.replace('@', '') if message.text.startswith('@') else message.text
    await state.update_data(username=username)
    await state.set_state(OrderStates.COMMENT)
    await message.answer("💬 Введите комментарий для продавца:")

@dp.message(OrderStates.COMMENT)
async def process_comment(message: types.Message, state: FSMContext):
    await state.update_data(comment=message.text)
    user_data = await state.get_data()
    
    # Формируем сообщение для администратора
    order_info = format_order(user_data, message.from_user.id)
    
    try:
        # Отправляем заказ администратору
        await bot.send_message(chat_id=ADMIN_CHAT_ID, text=order_info)
        logger.info(f"Заказ отправлен админу {ADMIN_CHAT_ID}")
    except Exception as e:
        logger.error(f"Ошибка отправки заказа админу: {e}")
        await message.answer("❌ Произошла ошибка при отправке заказа. Попробуйте позже.")
        await state.clear()
        return
    
    await message.answer(
        "✅ Ваш заказ отправлен! Скоро с вами свяжутся.\n\n"
        "📢 Не забудьте подписаться на наш канал, чтобы быть в курсе всех акций и новостей!",
        reply_markup=get_main_keyboard()
    )
    await state.clear()

def format_order(user_data, user_id):
    category = user_data.get('category', 'Не указано')
    product_name = user_data.get('product_name', 'Не указан')
    nickname = user_data.get('nickname', 'Не указан')
    username = user_data.get('username', 'Не указан')
    comment = user_data.get('comment', 'Нет комментария')
    
    # Получаем информацию о товаре
    items = load_items()
    price = "Не указана"
    description = "Не указано"
    
    if category in items:
        for item in items[category]:
            if item['name'] == product_name:
                price = item['price']
                description = item['description']
                break
    
    order_text = "🛒 НОВЫЙ ЗАКАЗ\n\n"
    order_text += f"📦 Товар: {product_name}\n"
    order_text += f"📁 Категория: {category}\n"
    order_text += f"💰 Цена: {price} руб.\n"
    order_text += f"📝 Описание: {description}\n"
    order_text += f"👤 Игровой никнейм: {nickname}\n"
    order_text += f"📱 Telegram: @{username}\n"
    order_text += f"🆔 ID пользователя: {user_id}\n"
    order_text += f"💬 Комментарий: {comment}\n"
    order_text += f"⏰ Время: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}"
    
    return order_text

# Обработчик для любых сообщений вне состояний
@dp.message()
async def handle_other_messages(message: types.Message):
    if is_admin(message.chat.id):
        await message.answer("👑 Используйте кнопки админ-панели или команду /admin.", reply_markup=get_admin_keyboard())
    else:
        await message.answer("🛒 Используйте кнопки меню или команду /start.", reply_markup=get_main_keyboard())

async def main():
    print("🤖 Бот запускается...")
    print(f"👑 Админский chat_id: {ADMIN_CHAT_ID}")
    await dp.start_polling(bot)

if __name__ == '__main__':
    asyncio.run(main())