from aiogram.fsm.state import State, StatesGroup


class GreetingFlow(StatesGroup):
    choosing_category = State()
    entering_name = State()
    entering_relationship = State()
    choosing_style = State()
    choosing_length = State()
    entering_wishes = State()
    ready = State()


class BroadcastFlow(StatesGroup):
    entering_text = State()


class AdminCategoryFlow(StatesGroup):
    entering_category = State()


class AdminUserFlow(StatesGroup):
    entering_user_id = State()
