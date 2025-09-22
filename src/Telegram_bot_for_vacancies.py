import telebot
from my_package import button_functions
from my_package import texts
from my_package import data_baze_function

bot = telebot.TeleBot("8473755742:AAGr5q5WhC10kt3hga9q9j8MClpFIyRFZrE")

data_baze_function.init_db()

user_status = {}




# Главное меню
@bot.message_handler(commands=["start"])
def start_handler(message):
    
    # Извлекаем идентификаторы
    chat_id, user_id, username = message.chat.id, message.from_user.id, message.from_user.username

    data_baze_function.add_user(user_id, username)

    # Главное меню бота
    bot.send_message(
        chat_id=chat_id,
        text=texts.welcome_text(),
        reply_markup=button_functions.main_menu_buttons(),
    )

# Кнопка помощь
@bot.callback_query_handler(func=lambda call: call.data in ["help"])
def help_handler(callback):

    # Извлекаем идентификаторы
    chat_id, message_id = (
        callback.message.chat.id,
        callback.message.id,
    )

    bot.edit_message_text(
        chat_id=chat_id,
        message_id=message_id,
        text=texts.help_text(),
        reply_markup=button_functions.back_to_main_menu_button(),
        parse_mode="Markdown",
    )

# Обработка разных статусов
@bot.message_handler(func=lambda message: user_status.get(message.from_user.id) == 'check_the_correctness_post')
def save_user_post(message):
    # Извлекаем идентификаторы
    chat_id, user_id = message.chat.id, message.from_user.id

    # Проверка правильности поста
    if user_status.get(user_id) == 'check_the_correctness_post':
        post_content = message.text
        text = f"✅ *Предварительный просмотр:*\n\n————————————\n{post_content}\n————————————\n\n*Всё верно?*"
        bot.send_message(chat_id, text, reply_markup=button_functions.right_or_no_button(), parse_mode='Markdown')

# Кнопка выложить пост
@bot.callback_query_handler(func=lambda call: call.data in ["send_post", "back_to_main_menu"])
def callback_answers(callback):

    # Извлекаем идентификаторы
    chat_id, message_id, user_id = (
        callback.message.chat.id,
        callback.message.id,
        callback.from_user.id
    )

    # Кнопка выложить пост
    if callback.data == "send_post":

        user_status[user_id] = 'check_the_correctness_post'

        bot.edit_message_text(
            chat_id=chat_id,
            message_id=message_id,
            text=texts.after_send_post_text(),
            reply_markup=button_functions.back_to_main_menu_button(),
            parse_mode="Markdown",
        )

    # Кнопка возврата в главное меню
    if callback.data == "back_to_main_menu":

        bot.edit_message_text(
            chat_id=chat_id,
            message_id=message_id,
            text=texts.welcome_text(),
            reply_markup=button_functions.main_menu_buttons(),
            parse_mode="Markdown",
        )


bot.polling()
