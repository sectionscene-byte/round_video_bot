# main_bot.py
import asyncio
from aiogram import Bot, Dispatcher, F
from aiogram.types import Message, InlineKeyboardMarkup, InlineKeyboardButton, CallbackQuery
from aiogram.filters import CommandStart
from circlevideo import make_circle_video  # импорт функции обработки видео

TOKEN = "7362320342:AAEnO_Y5Sv0CavQsuSRTqB3jz-ieGx1xoZ8"
bot = Bot(token=TOKEN)
dp = Dispatcher()

# Главное меню
def main_menu():
    keyboard = InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="Сделать видео круглым", callback_data="round_video")]
    ])
    return keyboard

# Команда /start
@dp.message(CommandStart())
async def cmd_start(message: Message):
    await message.answer("Привет! Чем могу помочь?", reply_markup=main_menu())

# Обработка кнопки меню
@dp.callback_query(F.data == "round_video")
async def round_video_callback(query: CallbackQuery):
    await query.message.answer("Отправьте видео, и оно будет преобразовано в круглый video_note.")
    await query.answer()

# Обработка видео
@dp.message(F.content_type == "video")
async def video_handler(message: Message):
    try:
        await make_circle_video(bot, message)
    except Exception as e:
        await message.answer(f"Произошла ошибка: {e}")

# Запуск бота
if __name__ == "__main__":
    asyncio.run(dp.start_polling(bot))
