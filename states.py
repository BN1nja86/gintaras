from aiogram.fsm.state import State, StatesGroup

class ClientRegistration(StatesGroup):
    waiting_for_fio = State()
    waiting_for_phone = State()

class MailingStates(StatesGroup):
    waiting_for_message = State()
    waiting_for_confirmation = State()