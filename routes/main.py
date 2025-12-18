from aiogram import Router
from aiogram.types import Message, InputFile, FSInputFile, InlineKeyboardButton, InlineKeyboardMarkup, ReplyKeyboardRemove, KeyboardButton, ReplyKeyboardMarkup
from keyboards.main import main_menu_kb, about_project_kb, about_invest_kb, main_admin_kb, cancel_kb, main_menu_kb, admin_panel_kb, links_kb, broker_kb
from aiogram import F as Filter
from aiogram.filters import Command
from utils import is_admin
from sqlalchemy.ext.asyncio import AsyncSession
from db.UserModel import Broker, Client
from sqlalchemy import select, func
from aiogram.fsm.context import FSMContext
from states import ClientRegistration, MailingStates
from datetime import datetime
import asyncio

main_router = Router(name=__name__)



@main_router.message(Command("start"))
async def message_handler(message: Message, session: AsyncSession):
    # Записываем данные о пользователе
    try:
        user = message.from_user
        
        # Проверяем, существует ли уже пользователь в базе
        existing_user = await session.execute(
            select(Broker).where(Broker.user_id == user.id)
        )
        existing_user = existing_user.scalar_one_or_none()
        
        if not existing_user:
            # Создаем новую запись
            broker = Broker()
            broker.user_id = user.id
            broker.username = user.username
            broker.first_name = user.first_name
            broker.last_name = user.last_name
            broker.date_joined = message.date  # дата регистрации
            
            session.add(broker)
            await session.commit()
        else:
            # Обновляем существующую запись (например, счетчик запусков)
            # existing_user.start_count = getattr(existing_user, 'start_count', 0) + 1
            # existing_user.last_start_date = message.date
            await session.commit()
            
    except Exception as e:
        # Логируем ошибку, но не прерываем работу бота
        print(f"Ошибка при сохранении данных пользователя: {e}")
        # Можно добавить откат транзакции при необходимости
        await session.rollback()

    kb = main_menu_kb()
    # if is_admin(message.from_user.id):
    #     # kb = main_admin_kb()
    #     await message.answer("Привет админ", reply_markup=kb)
    #     return
    # if message.text is not None:
    photo = FSInputFile("image/Welcome.jpg")
    welcome_text = ( 
"""🌟 Добро пожаловать в официальный бот проекта «Янтарный»! \n
Присоединяйтесь к сообществу тех, кто формирует будущее Калининградской области уже сегодня! \n
В этом боте вы:
✔️ Изучите проект: вся информация об инфраструктуре, целях и этапах проекта.
✔️ Найдете возможности: инвестиционные предложения с получением максимальной прибыли и условия для партнёрства.
✔️ Будете в центре событий: анонсы мероприятий, презентаций и эксклюзивные материалы. \n
Начните исследовать возможности прямо сейчас с помощью меню ниже. 👇""")
    await message.answer_photo(photo=photo, caption=welcome_text, reply_markup=kb)



@main_router.message(Filter.text == "☰ Главное меню")
async def back_to_main(message: Message):
    kb = main_menu_kb()
    await message.answer("Вы вернулись в главное меню", reply_markup=kb)



@main_router.message(Filter.text == "📌 Фиксация клиента")
async def start_client_registration(message: Message, state: FSMContext):
    kb = cancel_kb()
    await message.answer(
        "Для регистрации клиента пришлите мне его ФИО",
        reply_markup=kb
    )
    await state.set_state(ClientRegistration.waiting_for_fio)


@main_router.message(ClientRegistration.waiting_for_fio)
async def process_client_fio(message: Message, state: FSMContext, session: AsyncSession):
    # ПРОВЕРЯЕМ ОТМЕНУ ПЕРВЫМ ДЕЛОМ!
    kb = broker_kb()
    if message.text == "❌ Отмена":
        await state.clear()
        await message.answer("Регистрация клиента отменена", reply_markup=kb)
        return
    
    client_fio = message.text.strip()

    if not client_fio:
        await message.answer("Пожалуйста, введите корректное ФИО", reply_markup=cancel_kb())
        return
    
    await state.update_data(client_fio=client_fio)
    
    await message.answer(
        f"Принято! ФИО: {client_fio}\n\n"
        f"Теперь пришлите номер телефона клиента:",
        reply_markup=cancel_kb()
    )
    
    await state.set_state(ClientRegistration.waiting_for_phone)


@main_router.message(ClientRegistration.waiting_for_phone)
async def process_client_phone(message: Message, state: FSMContext, session: AsyncSession):
    # ПРОВЕРЯЕМ ОТМЕНУ ПЕРВЫМ ДЕЛОМ!
    kb = broker_kb()
    if message.text == "❌ Отмена":
        await state.clear()
        await message.answer("Регистрация клиента отменена", reply_markup=kb)
        return
    
    phone = message.text.strip()
    user_id = message.from_user.id
    
    data = await state.get_data()
    client_fio = data.get('client_fio', 'Не указано')
    
    if not phone or len(phone) < 10:
        await message.answer("Пожалуйста, введите корректный номер телефона")
        return
    
    client = Client()
    client.user_id = user_id
    client.client_fio = client_fio
    client.client_phone = phone
    
    try:
        session.add(client)
        await session.commit()

        await message.answer(
            f"✅ Клиент успешно зарегистрирован!\n\n"
            f"📋 ФИО: {client_fio}\n"
            f"📱 Телефон: {phone}",
            reply_markup=kb
        )
        
    except Exception as e:
        await message.answer(f"Ошибка при сохранении: {str(e)}")
    
    await state.clear()



@main_router.message(Filter.text == "🙎‍♂️ Мои клиенты")
async def show_my_clients(message: Message, session: AsyncSession):
    user_id = message.from_user.id
    
    # Получаем всех клиентов пользователя
    result = await session.execute(
        select(Client).where(Client.user_id == user_id)
    )
    clients = result.scalars().all()
    
    if not clients:
        await message.answer("У вас еще нет зарегистрированных клиентов")
        return
    
    # Формируем сообщение
    response = "📋 Ваши клиенты:\n\n"
    
    for i, client in enumerate(clients, 1):
        response += f"{i}. {client.client_fio}\n"
        if client.client_phone:
            response += f"   📱 {client.client_phone}\n"
        response += "\n"
    
    await message.answer(response)
    


@main_router.message(Filter.text == "🤔 О проекте")
async def about_project_handler(message: Message, session: AsyncSession):
    # user_id = message.from_user.id
    # username = message.from_user.username
    # text = message.text
    # print(f"userId: {user_id}, username: {username}: {text}")
    # broker = Broker()
    # broker.username = username
    # broker.text = text
    # broker.user_id = user_id
    # session.add(broker)
    # await session.commit()
    kb = about_project_kb()
    # if is_admin(message.from_user.id):
    #     kb = main_admin_kb()
    #     await message.answer("Привет админ", reply_markup=kb)
    #     return
    photo = FSInputFile("image/about_project.jpg")
    text = ( 
"""🎯 Наша ключевая задача — переосмыслить туризм в регионе.\n
Мы создаем альтернативу перенасыщенным курортным зонам: комфортную, организованную загородную среду для спокойного отдыха. Здесь вы сможете насладиться тишиной и гармонией, оставаясь в шаговой доступности от главных сокровищ Калининградской области:\n
• 🍲 Гастрономических — от сыров и морепродуктов до крафтового пива.
• 🏛️ Культурных — история от Тевтонского ордена до Иммануила Канта.
• 🌲 Природных — Куршская коса, янтарное побережье, заповедные леса.
• 🏖 Оздоровительных — спа-курорты, морской воздух и термальные источники. \n
Отдыхайте с чувством, а не в толпе.""")
    await message.answer_photo(photo=photo, caption=text, reply_markup=kb)



@main_router.message(Filter.text == "🏡 Курортный поселок")
async def resort_village_handler(message: Message):
    kb = about_project_kb()
    photo = FSInputFile("image/resort_village.jpg")
    text = ( 
"""📍 Идеальное расположение:
Находится рядом с главными туристическими магнитами Западного побережья 🧲. Легко добраться как из Калининграда, так и из любой точки области 🚗.\n
🏘️ Умная концепция территории:
Гости отеля и владельцы домов живут в гармонии 🤝. Общая современная инфраструктура — в свободном доступе, а приватность и покой каждого — под защитой.\n
📈 Инвестиционная перспектива:
Курортная зона активно развивается! Рост инфраструктуры и популярности напрямую повышает стоимость и привлекательность недвижимости в поселке 💹. Вкладывайтесь в будущее сегодня.""")
    await message.answer_photo(photo=photo, caption=text, reply_markup=kb)



@main_router.message(Filter.text == "🛏️ Гостиничный комплекс")
async def hotel_complex_handler(message: Message):
    kb = about_project_kb()
    photo = FSInputFile("image/hotel_complex.jpg")
    text = ( 
"""🏨 Отель 4* с атмосферой приватного клуба\n
Мы предлагаем не просто номера, а современные отдельно стоящие дома разного формата:
• От уютных студий для двоих 💑
• До просторных вилл на компанию друзей или семью 👨‍👩‍👧‍👦\n
✨ Ключевые преимущества:
✅ Свой вход и терраса у каждого дома — полная автономия.
✅ Абсолютное уединение — вы отдыхаете, как на своей приватной вилле.
✅ Вся инфраструктура загородного комплекса — в вашем распоряжении.\n
Идеальный баланс личного пространства и преимуществ большого отеля!""")
    await message.answer_photo(photo=photo, caption=text, reply_markup=kb)



@main_router.message(Filter.text == "🏖️ Санаторий")
async def sanatorium_handler(message: Message):
    kb = about_project_kb()
    photo = FSInputFile("image/sanatorium.jpg")
    text = ( 
"""🌲 Гармония природы + сила медицины = ваш идеальный отдых \n
Погрузитесь в атмосферу спокойствия среди живописных пейзажей. Здесь современный комфорт встречается с заботой о вашем благополучии. \n
✨ Что мы предлагаем:
• 🛌 Комфортабельные номера со всеми удобствами.
• 🛋️ Просторные зоны для отдыха и релаксации.
• 🩺 Современный медцентр с квалифицированными специалистами.
• 📋 Индивидуальные лечебные программы для восстановления сил. \n
Внимательный персонал, отличная инфраструктура и тёплая атмосфера создают идеальные условия для отдыха, который лечит душу и тело. \n
📍 В цифрах:
✔️ 200 номеров
✔️ 4 этажа
✔️ 12 000 м² общей площади""")
    await message.answer_photo(photo=photo, caption=text, reply_markup=kb)



@main_router.message(Filter.text == "✨ Деревня мастеров")
async def village_craft_handler(message: Message):
    kb = about_project_kb()
    photo = FSInputFile("image/village_craft.jpg")
    text = ( 
"""🛣️ Не просто остановка — а целое приключение! \n
Наша придорожная точка — это живая ремесленная деревня 🏡, где время останавливается. Идеально для короткой остановки (на час ⏱️) или неспешной прогулки (на полдня 🌤️). \n
✨ Что вас ждет:
• 🧺 Локальные продукты и авторские изделия от мастеров
• 🔨 Живые мастерские — смотрите, как рождаются уникальные вещи
• 🥖 Гастролавка и уютные уличные кафе
• 🎭 Небольшая событийная площадка — всегда что-то интересное \n
Это точка входа в наш проект, самостоятельная достопримечательность 🗺️ или идеальная остановка в маршруте группового тура.""")
    await message.answer_photo(photo=photo, caption=text, reply_markup=kb)



@main_router.message(Filter.text == "🔗 Ссылка на презентацию")
async def link_handler(message: Message):
    kb = about_project_kb()
    text = ( 
"""🚀 Хотите увидеть проект целиком? \n
Загляните «за кулисы»! Наша полная презентация покажет вам концепцию, планы и преимущества в деталях. 👇""")
    # СОЗДАЕМ INLINE-КНОПКУ ПОД СООБЩЕНИЕМ
    inline_kb = InlineKeyboardMarkup(
        inline_keyboard=[
            [InlineKeyboardButton(
                text="🔗 Ссылка на презентацию", 
                url="https://docs.google.com/presentation/d/1lbad9OskzvNRWbvPWFe4c4u_-_SUsLOjXvFVA8ok2oQ/edit?usp=sharing"
            )]
        ]
    )
    # Отправляем фото с текстом и inline-кнопкой
    await message.answer(text=text, reply_markup=inline_kb)
    # Если нужно также показать основное меню:
    await message.answer("Откройте для себя все детали, перейдя по ссылке! 😉", reply_markup=kb)




@main_router.message(Filter.text == "💰 Об инвестициях")
async def about_invest_handler(message: Message):
    kb = about_invest_kb()
    photo = FSInputFile("image/about_invest.jpg")
    text = ( 
"""🚀 Инвестируйте в будущее региона! Наши условия: \n
🎯 Старт от 250 000 ₽ — доступный порог входа.
🔐 Инвестиции через платформу «Вдело» — надежно и понятно.
📈 Выход с прибылью — планируется через 2 года.""")
    await message.answer_photo(photo=photo, caption=text, reply_markup=kb)



@main_router.message(Filter.text == "📋 Описание «Вдело»")
async def about_vdelo_handler(message: Message):
    kb = about_invest_kb()
    photo = FSInputFile("image/about_vdelo.jpg")
    text = ( 
""" """)
    await message.answer_photo(photo=photo, caption=text, reply_markup=kb)



@main_router.message(Filter.text == "🧭 Пошаговая инструкция")
async def instr_handler(message: Message):
    kb = about_invest_kb()
    photo = FSInputFile("image/instr.jpg")
    text = ( 
"""1️⃣ Переходим по ссылке:
https://vdelo.pro/ \n
2️⃣ Регистрируемся: Заполняем все необходимые данные в форме. \n
3️⃣ Вводим промокод (ОБЯЗАТЕЛЬНО!):
В специальном поле внизу формы укажите:
AQ72N9K4L3 🔑 \n
4️⃣ Пишем менеджеру: Отправьте ему сообщение для быстрой верификации (всего 5 минут!) ⚡️ \n
5️⃣ Пополняем баланс: Выбирайте удобный способ. \n
6️⃣ Инвестируем: Переходим в раздел «Акции» и выбираем проект «Янтарный» 💎""")
    await message.answer_photo(photo=photo, caption=text, reply_markup=kb)



@main_router.message(Filter.text == "👤 Контакты менеджеров для помощи в регистрации")
async def contacts_handler(message: Message):
    kb = about_invest_kb()
    text = ( 
"""🚀 Готовы начать? Наши менеджеры лично помогут с регистрацией на «ВДЕЛО», объяснят все детали и обеспечат гладкий старт вашим вложениям! 💼✨""")
    # СОЗДАЕМ INLINE-КНОПКУ ПОД СООБЩЕНИЕМ
    inline_kb = InlineKeyboardMarkup(
        inline_keyboard=[
            [  # Первый ряд - первая кнопка
                InlineKeyboardButton(
                    text="🙋‍♀️ Менеджер Алина", 
                    url="https://t.me/alina_5147"
                )
            ],
            [  # Второй ряд - вторая кнопка
                InlineKeyboardButton(
                    text="🙋‍♂️ Менеджер Богдан", 
                    url="https://t.me/BNinja86"
                )
            ]
        ]
    )
    # Отправляем фото с текстом и inline-кнопкой
    await message.answer(text=text, reply_markup=inline_kb)
    # Если нужно также показать основное меню:
    await message.answer("Свяжитесь и сделайте первый шаг к успешному инвестированию! 💼", reply_markup=kb)



@main_router.message(Filter.text == "🌐 Ссылка на презентацию")
async def link_handler(message: Message):
    kb = links_kb()
    text = ( 
"""🚀 Хотите увидеть проект целиком? \n
Загляните «за кулисы»! Наша полная презентация покажет вам концепцию, планы и преимущества в деталях. 👇""")
    inline_kb = InlineKeyboardMarkup(
        inline_keyboard=[
            [InlineKeyboardButton(
                text="🔗 Ссылка на презентацию", 
                url="https://docs.google.com/presentation/d/1lbad9OskzvNRWbvPWFe4c4u_-_SUsLOjXvFVA8ok2oQ/edit?usp=sharing"
            )]
        ]
    )
    await message.answer(text=text, reply_markup=inline_kb)
    await message.answer("Откройте для себя все детали, перейдя по ссылке! 😉", reply_markup=kb)



@main_router.message(Filter.text == "💎 Ссылка на канал")
async def link_handler(message: Message):
    kb = links_kb()
    text = ( 
"""📌 Подписывайтесь на наш канал 💬 \n
Здесь мы публикуем самые интересные и полезные материалы ежедневно!
✨ Свежие новости, сторис и многое другое ждут вас внутри!""")
    inline_kb = InlineKeyboardMarkup(
        inline_keyboard=[
            [InlineKeyboardButton(
                text="💎 Ссылка на канал", 
                url="https://example.com"
            )]
        ]
    )
    await message.answer(text=text, reply_markup=inline_kb)
    await message.answer("Станьте частью нашего сообщества — присоединяйтесь сейчас! 🤝", reply_markup=kb)



@main_router.message(Filter.text == "🔥 Ссылка на чат")
async def link_handler(message: Message):
    kb = links_kb()
    text = ( 
"""Присоединиться к живому обсуждению 💬 \n
Общайтесь с единомышленниками и экспертами в прямом эфире! 💬 
Здесь вы сможете задать вопросы, поделиться опытом и первыми узнавать важные новости. 🚀✨""")
    inline_kb = InlineKeyboardMarkup(
        inline_keyboard=[
            [InlineKeyboardButton(
                text="🔥 Ссылка на чат", 
                url="https://example.com"
            )]
        ]
    )
    await message.answer(text=text, reply_markup=inline_kb)
    await message.answer("Присоединиться к обсуждению 💬", reply_markup=kb)


@main_router.message(Filter.text == "🛠️ Админ-панель")
async def admin_panel_handler(message: Message, session: AsyncSession):
    # Проверяем права админа
    if not is_admin(message.from_user.id):
        await message.answer("У вас нет доступа к админ-панели")
        return
    
    kb = admin_panel_kb()
    
    # Получаем базовую статистику
    total_brokers = await session.execute(select(func.count(Broker.id)))
    total_brokers = total_brokers.scalar_one()
    
    text = (
        f"🛠️ Админ-панель\n\n"
        f"• Всего брокеров: {total_brokers}\n"
        f"Выберите действие из меню ниже:"
    )
    
    await message.answer(text, reply_markup=kb)


@main_router.message(Filter.text == "📊 Статистика брокеров")
async def brokers_statistics_handler(message: Message, session: AsyncSession):
    if not is_admin(message.from_user.id):
        await message.answer("У вас нет доступа")
        return
    
    # Получаем всех брокеров
    result = await session.execute(
        select(Broker).order_by(Broker.date_joined.desc())
    )
    brokers = result.scalars().all()
    
    if not brokers:
        await message.answer("В базе нет данных о брокерах")
        return
    
    # Форматируем вывод
    response = "📊 Список всех брокеров:\n\n"
    
    for i, broker in enumerate(brokers, 1):
        # Форматируем дату
        date_str = broker.date_joined.strftime("%d.%m.%Y") if broker.date_joined else "Не указано"
        
        response += f"{i}. {broker.first_name or ''} {broker.last_name or ''}\n"
        response += f"   👤 @{broker.username or 'нет username'}\n"
        response += f"   🆔 User ID: {broker.user_id}\n"
        response += f"   📅 Дата регистрации: {date_str}\n"
        response += "   ―――――――――――――――――――\n"

    if len(response) > 4000:
        for i in range(0, len(response), 4000):
            await message.answer(response[i:i+4000])
    else:
        await message.answer(response)


@main_router.message(Filter.text == "👥 Все клиенты")
async def all_clients_handler(message: Message, session: AsyncSession):
    if not is_admin(message.from_user.id):
        await message.answer("У вас нет доступа")
        return
    
    # Получаем всех клиентов с информацией о брокере
    result = await session.execute(
        select(Client, Broker.username)
        .join(Broker, Client.user_id == Broker.user_id)
        .order_by(Client.id.desc())
    )
    clients_data = result.all()
    
    if not clients_data:
        await message.answer("В базе нет клиентов")
        return
    
    # Считаем общее количество клиентов
    total_clients = await session.execute(select(func.count(Client.id)))
    total_clients = total_clients.scalar_one()
    
    # Считаем клиентов по брокерам
    brokers_stats = await session.execute(
        select(
            Broker.username, 
            func.count(Client.id).label('client_count')
        )
        .join(Client, Broker.user_id == Client.user_id)
        .group_by(Broker.user_id, Broker.username)
    )
    brokers_stats = brokers_stats.all()
    
    # Формируем ответ
    response = f"👥 Всего клиентов: {total_clients}\n\n"
    
    response += "📈 По брокерам:\n"
    for broker in brokers_stats:
        response += f"• @{broker.username or 'без username'}: {broker.client_count} клиентов\n"
    
    response += "\n📋 Последние клиенты:\n"
    for i, (client, broker_username) in enumerate(clients_data[:10], 1):
        response += f"{i}. {client.client_fio}\n"
        response += f"   📱 {client.client_phone or 'нет телефона'}\n"
        response += f"   👤 Брокер: @{broker_username or 'неизвестно'}\n"
        response += "   ―――――――――――――――――――\n"
    
    await message.answer(response)


@main_router.message(Filter.text == "🔗 Ссылки")
async def all_links_handler(message: Message):
    kb = links_kb()
    photo = FSInputFile("image/link.jpg")
    text = ( 
"""Ознакомиться с проектом подробнее вы можете по ссылкам ниже.""")
    # Отправляем фото с текстом и inline-кнопкой
    await message.answer_photo(photo=photo, caption=text, reply_markup=kb)

@main_router.message(Filter.text == "📌 Брокеру")
async def broker_handler(message: Message, session: AsyncSession):
    user_id = message.from_user.id
    
    # Получаем количество клиентов брокера
    client_count = await session.execute(
        select(func.count(Client.id)).where(Client.user_id == user_id)
    )
    client_count = client_count.scalar_one()
    
    # Получаем информацию о брокере
    broker_info = await session.execute(
        select(Broker).where(Broker.user_id == user_id)
    )
    broker = broker_info.scalar_one_or_none()
    
    # Формируем текст приветствия
    greeting = ""
    if broker and hasattr(broker, 'first_name') and broker.first_name:
        greeting = f"👤 {broker.first_name}"
        if hasattr(broker, 'last_name') and broker.last_name:
            greeting += f" {broker.last_name}"
    else:
        greeting = "👤 Брокер"
    
    # Формируем статистику
    stats_text = (
        f"{greeting}\n\n"
        f"• 👥 Всего клиентов: {client_count}\n\n"
    )
    
    stats_text += "Используйте меню ниже для работы:"
    
    kb = broker_kb()
    await message.answer(stats_text, reply_markup=kb)



@main_router.message(Filter.text == "📢 Рассылка")
async def mailing_start_handler(message: Message, state: FSMContext):
    """Начало создания рассылки"""
    if not is_admin(message.from_user.id):
        await message.answer("У вас нет доступа")
        return
    
    await message.answer(
        "📢 <b>Создание рассылки</b>\n\n"
        "Пришлите сообщение для рассылки. Вы можете использовать:\n"
        "• Текст\n"
        "• Фото с подписью\n"
        "• Видео с подписью\n"
        "• Документ с подписью\n\n"
        "Или отправьте /cancel для отмены",
        parse_mode="HTML",
        reply_markup=ReplyKeyboardRemove()
    )
    await state.set_state(MailingStates.waiting_for_message)


@main_router.message(MailingStates.waiting_for_message)
async def process_mailing_message(message: Message, state: FSMContext, session: AsyncSession):
    """Обработка сообщения для рассылки"""
    if message.text == "/cancel":
        await state.clear()
        kb = admin_panel_kb()
        await message.answer("Рассылка отменена", reply_markup=kb)
        return
    
    # Сохраняем данные сообщения в состоянии
    await state.update_data(
        message_id=message.message_id,
        chat_id=message.chat.id,
        content_type=message.content_type,
        caption=message.caption,
        text=message.text
    )
    
    # Создаем клавиатуру подтверждения
    confirm_kb = ReplyKeyboardMarkup(
        keyboard=[
            [KeyboardButton(text="✅ Отправить всем брокерам")],
            [KeyboardButton(text="❌ Отменить рассылку")]
        ],
        resize_keyboard=True
    )
    
    # Предпросмотр сообщения
    await message.answer(
        "📋 <b>Предпросмотр рассылки:</b>\n\n"
        "Сообщение сохранено. Выберите действие:",
        parse_mode="HTML",
        reply_markup=confirm_kb
    )
    
    # Отправляем копию сообщения для предпросмотра
    try:
        if message.content_type == "text":
            await message.answer(message.text)
        elif message.content_type == "photo":
            await message.answer_photo(
                photo=message.photo[-1].file_id,
                caption=message.caption
            )
        elif message.content_type == "video":
            await message.answer_video(
                video=message.video.file_id,
                caption=message.caption
            )
        elif message.content_type == "document":
            await message.answer_document(
                document=message.document.file_id,
                caption=message.caption
            )
    except Exception as e:
        await message.answer(f"Ошибка при предпросмотре: {str(e)}")
    
    await state.set_state(MailingStates.waiting_for_confirmation)


@main_router.message(MailingStates.waiting_for_confirmation)
async def confirm_mailing(message: Message, state: FSMContext, session: AsyncSession):
    """Подтверждение и отправка рассылки"""
    if message.text == "❌ Отменить рассылку":
        await state.clear()
        kb = admin_panel_kb()
        await message.answer("Рассылка отменена", reply_markup=kb)
        return
    
    if message.text != "✅ Отправить всем":
        await message.answer("Пожалуйста, выберите действие из кнопок ниже")
        return
    
    # Получаем данные из состояния
    data = await state.get_data()
    message_id = data.get('message_id')
    chat_id = data.get('chat_id')
    content_type = data.get('content_type')
    
    # Получаем всех брокеров
    result = await session.execute(select(Broker.user_id))
    brokers = result.scalars().all()
    
    if not brokers:
        await message.answer("Нет брокеров для рассылки")
        await state.clear()
        kb = admin_panel_kb()
        await message.answer("Возврат в админ-панель", reply_markup=kb)
        return
    
    total = len(brokers)
    successful = 0
    failed = 0
    
    # Отправляем сообщение о начале рассылки
    progress_msg = await message.answer(f"📤 Начинаем рассылку...\nОбработано: 0/{total}")
    
    # Отправляем сообщение каждому брокеру
    for i, user_id in enumerate(brokers, 1):
        try:
            # Копируем сообщение
            if content_type == "text":
                await message.bot.copy_message(
                    chat_id=user_id,
                    from_chat_id=chat_id,
                    message_id=message_id
                )
            elif content_type == "photo":
                await message.bot.copy_message(
                    chat_id=user_id,
                    from_chat_id=chat_id,
                    message_id=message_id
                )
            elif content_type == "video":
                await message.bot.copy_message(
                    chat_id=user_id,
                    from_chat_id=chat_id,
                    message_id=message_id
                )
            elif content_type == "document":
                await message.bot.copy_message(
                    chat_id=user_id,
                    from_chat_id=chat_id,
                    message_id=message_id
                )
            
            successful += 1
            
            # Обновляем прогресс каждые 10 сообщений
            if i % 10 == 0:
                await progress_msg.edit_text(
                    f"📤 Рассылка в процессе...\n"
                    f"Обработано: {i}/{total}\n"
                    f"✅ Успешно: {successful}\n"
                    f"❌ Ошибок: {failed}"
                )
            
            # Небольшая задержка, чтобы не превысить лимиты Telegram
            await asyncio.sleep(0.1)
            
        except Exception as e:
            failed += 1
            print(f"Ошибка при отправке пользователю {user_id}: {str(e)}")
    
    # Итоговое сообщение
    await progress_msg.edit_text(
        f"✅ <b>Рассылка завершена!</b>\n\n"
        f"📊 <b>Статистика:</b>\n"
        f"• Всего получателей: {total}\n"
        f"• ✅ Успешно отправлено: {successful}\n"
        f"• ❌ Не удалось отправить: {failed}\n\n"
        f"Процент доставки: {(successful/total*100):.1f}%",
        parse_mode="HTML"
    )
    
    # Очищаем состояние и возвращаем в админ-панель
    await state.clear()
    kb = admin_panel_kb()
    await message.answer("Возврат в админ-панель", reply_markup=kb)


@main_router.message(Command("cancel"))
async def cancel_handler(message: Message, state: FSMContext):
    """Обработчик команды отмены"""
    current_state = await state.get_state()
    if current_state is None:
        return
    
    await state.clear()
    if is_admin(message.from_user.id):
        kb = admin_panel_kb()
        await message.answer("Действие отменено", reply_markup=kb)
    else:
        kb = main_menu_kb()
        await message.answer("Действие отменено", reply_markup=kb)