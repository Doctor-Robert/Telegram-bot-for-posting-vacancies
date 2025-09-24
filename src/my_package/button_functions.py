from telebot import types

# Главное меню
def main_menu_buttons():
    kb = types.InlineKeyboardMarkup()
    btm1 = types.InlineKeyboardButton(text="📤 ВЫЛОЖИТЬ ПОСТ", callback_data='send_post')
    btm2 = types.InlineKeyboardButton(text="🏠 ПРОФИЛЬ", callback_data='profile')
    btm3 = types.InlineKeyboardButton(text="❓ ПОМОЩЬ ", callback_data='help')
    kb.add(btm1)
    kb.add(btm2, btm3)
    return kb

# Возвращение в Главное меню
def back_to_main_menu_button():
    kb = types.InlineKeyboardMarkup()
    btm1 = types.InlineKeyboardButton(text="📋 ГЛАВНОЕ МЕНЮ", callback_data='back_to_main_menu')
    kb.add(btm1)
    return kb

# Кнопки проверки правильности поста
def right_or_no_button():
    kb = types.InlineKeyboardMarkup()
    btm1 = types.InlineKeyboardButton(text="✅ ВСЁ ВЕРНО, ОТПРАВИТЬ", callback_data='moderation')
    btm2 = types.InlineKeyboardButton(text="✏️ РЕДАКТИРОВАТЬ", callback_data='send_post')
    kb.add(btm1, btm2)
    return kb