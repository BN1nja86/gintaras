from aiogram.types import (
    InlineKeyboardButton,
    InlineKeyboardMarkup,
    KeyboardButton,
    ReplyKeyboardMarkup,
)
from utils import is_admin


def main_menu_kb():
    kb = [
        [KeyboardButton(text="🤔 О проекте"), KeyboardButton(text="💰 Об инвестициях")],
        [KeyboardButton(text="🔗 Ссылки"), KeyboardButton(text="📌 Брокеру")]
    ]
    if is_admin:
        kb.append([KeyboardButton(text="🛠️ Админ-панель")])
    greet_kb = ReplyKeyboardMarkup(resize_keyboard=True, keyboard=kb)
    return greet_kb

def links_kb():
    kb = [
        [KeyboardButton(text="💎 Ссылка на канал"), KeyboardButton(text="🔥 Ссылка на чат")],
        [KeyboardButton(text="🌐 Ссылка на презентацию")],
        [KeyboardButton(text="☰ Главное меню")]
    ]
    greet_kb = ReplyKeyboardMarkup(resize_keyboard=True, keyboard=kb)
    return greet_kb

def broker_kb():
    kb = [
        [KeyboardButton(text="📌 Фиксация клиента"), KeyboardButton(text="🙎‍♂️ Мои клиенты")],
        [KeyboardButton(text="☰ Главное меню")]
    ]
    greet_kb = ReplyKeyboardMarkup(resize_keyboard=True, keyboard=kb)
    return greet_kb

# def admin_panel_kb():
#     kb = [
#         [KeyboardButton(text="Запустить рассылку"), KeyboardButton(text="Все брокеры")],
#         [KeyboardButton(text="Активность за сегодня")],
#         [KeyboardButton(text="Информация по брокеру")],
#         [KeyboardButton(text="☰ Главное меню")]
#     ]

def admin_panel_kb():
    kb = [
        [KeyboardButton(text="📊 Статистика брокеров"), KeyboardButton(text="👥 Все клиенты")],
        [KeyboardButton(text="📢 Рассылка")],
        [KeyboardButton(text="☰ Главное меню")]
    ]
    greet_kb = ReplyKeyboardMarkup(resize_keyboard=True, keyboard=kb)
    return greet_kb


def main_admin_kb():
    kb = [[KeyboardButton(text="Статистика")], [KeyboardButton(text="🤔 О проекте")]
    ]
    greet_kb = ReplyKeyboardMarkup(resize_keyboard=True, keyboard=kb)
    return greet_kb


def about_project_kb():
    kb = [
        [KeyboardButton(text="🏡 Курортный поселок"), KeyboardButton(text="🛏️ Гостиничный комплекс")],
        [KeyboardButton(text="🏖️ Санаторий"), KeyboardButton(text="✨ Деревня мастеров")],
        [KeyboardButton(text="🔗 Ссылка на презентацию")],
        [KeyboardButton(text="☰ Главное меню")]
    ]
    greet_kb = ReplyKeyboardMarkup(resize_keyboard=True, keyboard=kb)
    return greet_kb

def about_invest_kb():
    kb = [
        [KeyboardButton(text="📋 Описание «Вдело»"), KeyboardButton(text="🧭 Пошаговая инструкция")],
        [KeyboardButton(text="👤 Контакты менеджеров для помощи в регистрации")],
        [KeyboardButton(text="☰ Главное меню")]
    ]
    greet_kb = ReplyKeyboardMarkup(resize_keyboard=True, keyboard=kb)
    return greet_kb

def cancel_kb():
    kb = [
        [KeyboardButton(text="❌ Отмена")]
    ]
    greet_kb = ReplyKeyboardMarkup(resize_keyboard=True, keyboard=kb)
    return greet_kb

def clients_kb():
    kb = [
        [KeyboardButton(text="🙎‍♂️ Мои клиенты")]
    ]
    greet_kb = ReplyKeyboardMarkup(resize_keyboard=True, keyboard=kb)
    return greet_kb