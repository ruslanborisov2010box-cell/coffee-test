import asyncio
from aiogram import Bot, Dispatcher, types
from aiogram.types import ReplyKeyboardMarkup, KeyboardButton, InlineKeyboardMarkup, InlineKeyboardButton
from aiogram.filters import Command
from aiogram.fsm.storage.memory import MemoryStorage

TOKEN = "8570103774:AAFX3eG04M3bK6I5xYJ1cZO3pZKFY24MUJk"

bot = Bot(token=TOKEN)
dp = Dispatcher(storage=MemoryStorage())

# -----------------------
# ДАННЫЕ
# -----------------------

products = {
    "coffee": [
        {"id": 1, "name": "Латте", "price": 3.5, "desc": "Нежный кофе с молоком"},
        {"id": 2, "name": "Эспрессо", "price": 2.0, "desc": "Классический крепкий кофе"},
    ],
    "bakery": [
        {"id": 3, "name": "Круассан", "price": 2.5, "desc": "Свежая выпечка"},
    ],
    "drinks": [
        {"id": 4, "name": "Апельсиновый сок", "price": 3.0, "desc": "Свежевыжатый"},
    ]
}

user_carts = {}
user_profiles = {}

ADMIN_ID = 123456789  # сюда вставь свой Telegram ID

# -----------------------
# КЛАВИАТУРЫ
# -----------------------

def main_menu():
    kb = ReplyKeyboardMarkup(
        keyboard=[
            [KeyboardButton(text="📋 Меню"), KeyboardButton(text="🛒 Сделать заказ")],
            [KeyboardButton(text="📍 Наши точки"), KeyboardButton(text="🎁 Акции")],
            [KeyboardButton(text="👤 Личный кабинет"), KeyboardButton(text="📞 Связаться")]
        ],
        resize_keyboard=True
    )
    return kb

def catalog_menu():
    kb = InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="☕ Кофе", callback_data="cat_coffee")],
        [InlineKeyboardButton(text="🥐 Выпечка", callback_data="cat_bakery")],
        [InlineKeyboardButton(text="🧃 Напитки", callback_data="cat_drinks")]
    ])
    return kb

# -----------------------
# СТАРТ
# -----------------------

@dp.message(Command("start"))
async def start(message: types.Message):
    await message.answer(
        "☕ Добро пожаловать в Urban Brew!\nВыберите действие:",
        reply_markup=main_menu()
    )

# -----------------------
# МЕНЮ
# -----------------------

@dp.message(lambda m: m.text == "📋 Меню")
async def show_menu(message: types.Message):
    await message.answer("Выберите категорию:", reply_markup=catalog_menu())

@dp.callback_query(lambda c: c.data.startswith("cat_"))
async def show_category(callback: types.CallbackQuery):
    category = callback.data.split("_")[1]
    items = products.get(category, [])

    for item in items:
        kb = InlineKeyboardMarkup(inline_keyboard=[
            [InlineKeyboardButton(
                text=f"Добавить 🛒 ({item['price']}€)",
                callback_data=f"add_{item['id']}"
            )]
        ])

        await callback.message.answer(
            f"🍽 {item['name']}\n{item['desc']}\n💰 {item['price']}€",
            reply_markup=kb
        )

# -----------------------
# КОРЗИНА
# -----------------------

@dp.callback_query(lambda c: c.data.startswith("add_"))
async def add_to_cart(callback: types.CallbackQuery):
    user_id = callback.from_user.id
    product_id = int(callback.data.split("_")[1])

    user_carts.setdefault(user_id, []).append(product_id)

    await callback.answer("Добавлено в корзину 🛒")

@dp.message(lambda m: m.text == "🛒 Сделать заказ")
async def show_cart(message: types.Message):
    user_id = message.from_user.id
    cart = user_carts.get(user_id, [])

    if not cart:
        await message.answer("Корзина пуста")
        return

    text = "🛒 Ваша корзина:\n"
    total = 0

    for pid in cart:
        for cat in products.values():
            for item in cat:
                if item["id"] == pid:
                    text += f"- {item['name']} ({item['price']}€)\n"
                    total += item["price"]

    text += f"\nИтого: {total}€"

    kb = InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="Оформить заказ", callback_data="checkout")]
    ])

    await message.answer(text, reply_markup=kb)

# -----------------------
# ЗАКАЗ
# -----------------------

@dp.callback_query(lambda c: c.data == "checkout")
async def checkout(callback: types.CallbackQuery):
    kb = InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="Самовывоз", callback_data="pickup")],
        [InlineKeyboardButton(text="Доставка", callback_data="delivery")]
    ])

    await callback.message.answer("Выберите способ получения:", reply_markup=kb)

@dp.callback_query(lambda c: c.data in ["pickup", "delivery"])
async def order_type(callback: types.CallbackQuery):
    await callback.message.answer("✅ Заказ принят!\nМы готовим его ☕")

# -----------------------
# ЛИЧНЫЙ КАБИНЕТ
# -----------------------

@dp.message(lambda m: m.text == "👤 Личный кабинет")
async def profile(message: types.Message):
    user = message.from_user

    text = f"""
👤 Ваш профиль:
Имя: {user.full_name}
ID: {user.id}

📦 История заказов:
(в разработке)
"""
    await message.answer(text)

# -----------------------
# ТОЧКИ
# -----------------------

@dp.message(lambda m: m.text == "📍 Наши точки")
async def locations(message: types.Message):
    kb = InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(
            text="Открыть карту",
            url="https://maps.google.com"
        )]
    ])

    await message.answer(
        "📍 Urban Brew\nFrankfurt\nMain Street 1",
        reply_markup=kb
    )

# -----------------------
# АКЦИИ
# -----------------------

@dp.message(lambda m: m.text == "🎁 Акции")
async def promos(message: types.Message):
    await message.answer("🎉 Сегодня: -20% на латте!")

# -----------------------
# КОНТАКТЫ
# -----------------------

@dp.message(lambda m: m.text == "📞 Связаться")
async def contact(message: types.Message):
    await message.answer("📞 Напишите нам: @your_manager")

# -----------------------
# ЗАПУСК
# -----------------------

async def main():
    await dp.start_polling(bot)

if __name__ == "__main__":
    asyncio.run(main())
