import os
from pathlib import Path
from aiogram import Router
from aiogram.types import Message, InlineKeyboardMarkup, InlineKeyboardButton
from aiogram.types import FSInputFile
from aiogram.filters import Filter

# Создаем роутер
link_router = Router()

# Ваш кастомный фильтр (адаптируем под вашу структуру)
class TextFilter(Filter):
    def __init__(self, text: str):
        self.text = text
    
    async def __call__(self, message: Message) -> bool:
        return message.text == self.text

# Функция для получения основной клавиатуры
def get_main_keyboard():
    """Импортирует и возвращает основную клавиатуру"""
    try:
        # Импортируем здесь, чтобы избежать циклических импортов
        from keyboards.main import about_project_kb
        return about_project_kb()
    except ImportError:
        # Запасной вариант если не удалось импортировать
        from aiogram.types import ReplyKeyboardMarkup, KeyboardButton
        return ReplyKeyboardMarkup(
            keyboard=[
                [KeyboardButton(text="🏡 Курортный поселок")],
                [KeyboardButton(text="🏨 Бутик-отель")],
                [KeyboardButton(text="↩️ Назад")]
            ],
            resize_keyboard=True
        )

@link_router.message(TextFilter("🔗 Ссылка на презентацию"))
async def link_handler(message: Message):
    # Получаем клавиатуру
    kb = get_main_keyboard()
    
    # Формируем путь к изображению
    base_dir = Path(__file__).parent.parent  # Поднимаемся на уровень выше от routes/
    image_path = base_dir / "image" / "link.jpg"
    
    # Текст сообщения
    text = (
        "🚀 Хотите увидеть проект целиком? \n\n"
        "Загляните «за кулисы»! Наша полная презентация покажет вам концепцию, "
        "планы и преимущества в деталях. 👇"
    )
    
    # Создаем inline-кнопку
    inline_kb = InlineKeyboardMarkup(
        inline_keyboard=[
            [InlineKeyboardButton(
                text="📊 Открыть презентацию", 
                url="https://docs.google.com/presentation/d/1lbad9OskzvNRWbvPWFe4c4u_-_SUsLOjXvFVA8ok2oQ/edit?usp=sharing"
            )]
        ]
    )
    
    # Проверяем существование файла изображения
    if image_path.exists():
        try:
            photo = FSInputFile(str(image_path))
            await message.answer_photo(
                photo=photo, 
                caption=text, 
                reply_markup=inline_kb
            )
        except Exception as e:
            print(f"Ошибка при отправке фото: {e}")
            # Отправляем только текст если фото не отправилось
            await message.answer(text, reply_markup=inline_kb)
    else:
        # Если файл не найден, отправляем только текст
        print(f"⚠️ Файл не найден: {image_path}")
        await message.answer(text, reply_markup=inline_kb)
    
    # Отправляем основное меню
    await message.answer("Выберите раздел:", reply_markup=kb)