import telebot
import sqlite3
from telebot import types

bot = telebot.TeleBot('8473755742:AAGr5q5WhC10kt3hga9q9j8MClpFIyRFZrE')

def init_db():
    conn = sqlite3.connect("work_bot.db")
    cur = conn.cursor()

    cur.execute('''
        CREATE TABLE IF NOT EXISTS users (
            user_id INTEGER PRIMARY KEY,
            username TEXT,
            status TEXT DEFAULT 'user'
        )
    ''')

    cur.execute('''
        CREATE TABLE IF NOT EXISTS posts (
            post_id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER,
            content TEXT,
            approval_status TEXT DEFAULT '🕐 На модерации',
            status TEXT DEFAULT 'user',
            admin_comment TEXT DEFAULT NULL,
            FOREIGN KEY (user_id) REFERENCES users (user_id)
        )
    ''')

    conn.commit()
    conn.close()
init_db()

user_status = {}
user_states = {}
save_post = {}
post_id = None
ADMIN_IDS = [676159532]
GROUP_CHAT_ID = -1001746396097

@bot.message_handler(commands=['start'])
def start_handler(message):
    user_id = message.from_user.id
    add_user(message.from_user.id, message.from_user.username)
    if len(message.text.split()) > 1 and message.text.split()[1] == 'post':
        # Если перешли по кнопке из группы
        kb = display_the_back_button()
        text = (
            "👋 *Добро пожаловать в главный бот по работе в Казани!* 💼\n\n"
            "📝 *Давайте создадим ваше первое объявление!*\n\n"
            "• *Заголовок* (например: \"Срочно требуются грузчики на склад\")\n"
            "• *Подробное описание*: задачи, условия, требования\n"
            "• *Условия оплаты*: \"2000 руб/смена\", \"договорная\", \"почасовая\"\n"
            "• *Контакты*: телефон, Telegram для связи\n\n"
            "📨 *Отправьте мне пост одним сообщением* 👇"
        )
        user_states[user_id] = 'waiting_for_post'
        bot.send_message(message.chat.id, text, reply_markup=kb, parse_mode='Markdown')
    else:
        # Обычное меню
        kb = display_the_start_menu_button()
        bot.send_message(message.chat.id, "👋 Добро пожаловать в главный бот по работе в Казани! 💼\n\nЗдесь ты можешь моментально разместить своё предложение о работе или подработке 🚀\nОбъявление сразу увидят тысячи исполнителей в нашем чате! 👀👥\n\n⚡ Быстро, без посредников и комиссий. ✅\n\nВыбери, что тебе нужно: 👇", reply_markup=kb)

@bot.message_handler(func=lambda message: user_states.get(message.from_user.id) == 'waiting_for_post')
def save_user_post(message):
    kb = display_the_yes_or_no_button()
    post_content = message.text
    save_post[message.from_user.id] = message.text
    bot.send_message(message.chat.id, f"✅ *Предварительный просмотр:*\n\n————————————\n{post_content}\n————————————\n\n*Всё верно?*", reply_markup=kb, parse_mode='Markdown')

@bot.callback_query_handler(func=lambda call: call.data == 'post_a_post')
def accepting_post(callback):
    user_id = callback.from_user.id
    user_states[user_id] = 'waiting_for_post'
    kb = display_the_back_button()
    text = '📝 *Чтобы ваше объявление одобрили, оформите его по примеру:*\n\n• *Заголовок* (например: "Срочно требуются грузчики на склад")\n• *Подробное описание*: задачи, условия, требования\n• *Условия оплаты*: "2000 руб/смена", "договорная", "почасовая"\n• *Контакты*: телефон, Telegram для связи\n\n📨 Отправьте мне пост одним сообщением'
    bot.edit_message_text(chat_id=callback.message.chat.id, message_id=callback.message.id, text=text, reply_markup= kb, parse_mode='Markdown')

@bot.callback_query_handler(func=lambda call: call.data == 'add_post')
def confirm_post(callback):
    user_id = callback.from_user.id
    username = callback.from_user.username
    post_content = save_post[user_id]
    add_post(user_id, post_content, username)

    user_states[user_id] = None
    save_post[user_id] = None
    kb = display_the_start_menu_button()
    text = '✅ *Отлично!* Ваш пост принят на модерацию.\n\nКак только решение будет принято, мы вам сообщим.\n\nСпасибо, что пользуетесь нашим сервисом! 🙏'
    bot.edit_message_text(chat_id=callback.message.chat.id, message_id=callback.message.id, text=text, reply_markup= kb, parse_mode='Markdown')

@bot.callback_query_handler(func=lambda call: call.data == 'view_posts')
def show_user_posts(callback):
    global post_id
    user_id = callback.from_user.id
    posts = get_user_posts(user_id)
    post_id = 0
    if not posts:
        text = '📭 *У вас пока нет активных объявлений.*\n\nНажмите "📤 ВЫЛОЖИТЬ ПОСТ", чтобы создать первое! 👨‍💻'
        kb = display_the_back_button()
        bot.edit_message_text(chat_id=callback.message.chat.id, message_id=callback.message.id, text=text, reply_markup= kb, parse_mode='Markdown')
    elif post_id + 1 == len(posts):
        kb = display_the_back_button()
        text = f"📋 *Ваше объявление:*\n\n{posts[post_id]['content']}\n\n*Статус:* {posts[post_id]['approval_status']}"
        bot.edit_message_text(chat_id=callback.message.chat.id, message_id=callback.message.id, text=text, reply_markup= kb, parse_mode='Markdown')
    else:
        kb = display_before_post_button()
        text = f"📋 *Ваше объявление:*\n\n{posts[post_id]['content']}\n\n*Статус:* {posts[post_id]['approval_status']}"
        bot.edit_message_text(chat_id=callback.message.chat.id, message_id=callback.message.id, text=text, reply_markup= kb, parse_mode='Markdown')

@bot.callback_query_handler(func=lambda call: call.data == 'before_post')
def show_user_posts(callback):
    global post_id
    user_id = callback.from_user.id
    posts = get_user_posts(user_id)
    if post_id + 1 != len(posts):
        post_id += 1

    if post_id + 1 == len(posts):
        kb = display_next_post_button()
        text = f"📋 *Ваше объявление:*\n\n{posts[post_id]['content']}\n\n*Статус:* {posts[post_id]['approval_status']}"
        bot.edit_message_text(chat_id=callback.message.chat.id, message_id=callback.message.id, text=text, reply_markup= kb, parse_mode='Markdown')
    else:
        kb = display_before_and_next_post_button()
        text = f"📋 *Ваше объявление:*\n\n{posts[post_id]['content']}\n\n*Статус:* {posts[post_id]['approval_status']}"
        bot.edit_message_text(chat_id=callback.message.chat.id, message_id=callback.message.id, text=text, reply_markup= kb, parse_mode='Markdown')

@bot.callback_query_handler(func=lambda call: call.data == 'next_post')
def show_user_posts(callback):
    global post_id
    user_id = callback.from_user.id
    posts = get_user_posts(user_id)
    if post_id - 1 != -1:
        post_id -= 1
    
    if post_id - 1 == -1:
        kb = display_before_post_button()
        text = f"📋 *Ваше объявление:*\n\n{posts[post_id]['content']}\n\n*Статус:* {posts[post_id]['approval_status']}"
        bot.edit_message_text(chat_id=callback.message.chat.id, message_id=callback.message.id, text=text, reply_markup= kb, parse_mode='Markdown')
    else:
        kb = display_before_and_next_post_button()
        text = f"📋 *Ваше объявление:*\n\n{posts[post_id]['content']}\n\n*Статус:* {posts[post_id]['approval_status']}"
        bot.edit_message_text(chat_id=callback.message.chat.id, message_id=callback.message.id, text=text, reply_markup= kb, parse_mode='Markdown')

@bot.callback_query_handler(func= lambda call: call.data == 'help')
def help_handler(callback):
    kb = display_the_back_button()
    text = "🆘 *Центр поддержки*\n\nПо вопросам модерации, сотрудничества или техническим проблемам обращайтесь к администратору: @admgrz\n\nМы всегда рады помочь! 🤝"
    bot.edit_message_text(chat_id=callback.message.chat.id, message_id=callback.message.id, text=text, reply_markup= kb, parse_mode='Markdown')

@bot.callback_query_handler(func=lambda call: call.data == ('back'))
def start_menu(callback):
    user_states[callback.from_user.id] = None
    kb = display_the_start_menu_button()
    bot.edit_message_text(chat_id=callback.message.chat.id, message_id=callback.message.id, text= "👋 Добро пожаловать в главный бот по работе в Казани! 💼\n\nЗдесь ты можешь моментально разместить своё предложение о работе или подработке 🚀\nОбъявление сразу увидят тысячи исполнителей в нашем чате! 👀👥\n\n⚡ Быстро, без посредников и комиссий. ✅\n\nВыбери, что тебе нужно: 👇",reply_markup=kb)

@bot.message_handler(commands=['send'])
def send_message(message):
    if message.from_user.id == ADMIN_IDS[0]:
        kb = types.InlineKeyboardMarkup()
        btm1 = types.InlineKeyboardButton("📤 Разместить объявление", url="https://t.me/KazanRabotaa_bot?start=post")
        kb.add(btm1)
        text = "🤝 ИЩЕШЬ РАБОТУ ИЛИ РАБОТНИКОВ?\n\nНажмите кнопку ниже, чтобы быстро разместить своё объявление в нашем боте! 👇\n\n@KazanRabotaa_bot"
        bot.send_message(GROUP_CHAT_ID, text, reply_markup=kb)

# Обработчик админских кнопок
@bot.callback_query_handler(func=lambda call: call.data.startswith('approve_'))
def approve_post(callback):
    post_id = int(callback.data.split('_')[1])
    update_post_status(post_id, '✅ Одобрено')

    bot.edit_message_text(
        chat_id=callback.message.chat.id,
        message_id=callback.message.id,
        text=f"✅ Пост {post_id} одобрен"
    )
    post_data = get_post_data(post_id)
    if post_data:
        author_id = post_data['user_id']
        content = post_data['content']
        
        # Отправляем уведомление автору
        kb = display_the_back_button()
        text = "✅ *Отличные новости!* Ваше объявление одобрено и опубликовано в канале.\n\nСпасибо, что выбрали наш сервис! ✨"
        bot.send_message(author_id, text, reply_markup=kb, parse_mode='Markdown')
        
        # Публикуем пост в группе
        try:
            bot.send_message(GROUP_CHAT_ID, content)
        except Exception as e:
            print(f"Ошибка отправки в группу: {e}")

@bot.callback_query_handler(func=lambda call: call.data.startswith('reject_'))
def reject_post(callback):
    post_id = int(callback.data.split('_')[1])
    update_post_status(post_id, '❌ Отклонено')
    user_id = callback.from_user.id
    user_states[user_id] = f'waiting_reason_{post_id}'
    bot.edit_message_text(
        chat_id=callback.message.chat.id,
        message_id=callback.message.id,
        text=f"❌ Пост отклонен, напишите причину"
    )

@bot.message_handler(func=lambda message: user_states.get(message.from_user.id) and user_states.get(message.from_user.id).startswith('waiting_reason'))
def save_user_post(message):
    user_id = message.from_user.id
    post_id = int(user_states[user_id].split('_')[2])
    post_data = get_post_data(post_id)

    if post_data:
        author_id = post_data['user_id']
        
        # Отправляем уведомление автору
        kb = display_the_back_button()
        text = f"😔 К сожалению, ваше объявление *не прошло модерацию*.\n\n*Причина:*\n{message.text}\n\nВы можете создать новый пост, исправив указанные замечания. 🛠"
        bot.send_message(author_id, text, reply_markup=kb, parse_mode='Markdown')

def update_post_status(post_id, status):
    conn = get_db_connection()
    cur = conn.cursor()
    cur.execute(
        'UPDATE posts SET approval_status = ? WHERE post_id = ?',
        (status, post_id)
    )
    conn.commit()
    conn.close()

# Функции
def display_the_start_menu_button():
    kb = types.InlineKeyboardMarkup()
    btm1 = types.InlineKeyboardButton(text="📤 ВЫЛОЖИТЬ ПОСТ", callback_data='post_a_post')
    btm2 = types.InlineKeyboardButton(text="📊 МОИ ПОСТЫ", callback_data='view_posts')
    btm3 = types.InlineKeyboardButton(text="❓ ПОМОЩЬ ", callback_data='help')
    kb.add(btm1)
    kb.add(btm2, btm3)
    return kb

def display_the_back_button():
    kb = types.InlineKeyboardMarkup()
    btm1 = types.InlineKeyboardButton(text="📋 ГЛАВНОЕ МЕНЮ", callback_data='back')
    kb.add(btm1)
    return kb

def display_the_yes_or_no_button():
    kb = types.InlineKeyboardMarkup()
    btm1 = types.InlineKeyboardButton(text="✅ ВСЁ ВЕРНО, ОТПРАВИТЬ", callback_data='add_post')
    btm2 = types.InlineKeyboardButton(text="✏️ РЕДАКТИРОВАТЬ", callback_data='post_a_post')
    kb.add(btm1, btm2)
    return kb

def display_before_post_button():
    kb = types.InlineKeyboardMarkup()
    btm1 = types.InlineKeyboardButton(text="📋 ГЛАВНОЕ МЕНЮ", callback_data='back')
    btm2 = types.InlineKeyboardButton(text="⬅️ НАЗАД", callback_data='before_post')
    kb.add(btm2)
    kb.add(btm1)
    return kb

def display_before_and_next_post_button():
    kb = types.InlineKeyboardMarkup()
    btm1 = types.InlineKeyboardButton(text="📋 ГЛАВНОЕ МЕНЮ", callback_data='back')
    btm2 = types.InlineKeyboardButton(text="⬅️ НАЗАД", callback_data='before_post')
    btm3 = types.InlineKeyboardButton(text="ВПЕРЁД ➡️", callback_data='next_post')
    kb.add(btm2,btm3)
    kb.add(btm1)
    return kb

def display_next_post_button():
    kb = types.InlineKeyboardMarkup()
    btm1 = types.InlineKeyboardButton(text="📋 ГЛАВНОЕ МЕНЮ", callback_data='back')
    btm2 = types.InlineKeyboardButton(text="ВПЕРЁД ➡️", callback_data='next_post')
    kb.add(btm2)
    kb.add(btm1)
    return kb

def get_db_connection():
    conn = sqlite3.connect('work_bot.db')
    conn.row_factory = sqlite3.Row
    return conn

def add_user(user_id, username):
    conn = get_db_connection()
    cur = conn.cursor()
    cur.execute(
        'INSERT OR IGNORE INTO users (user_id, username) VALUES (?, ?)',
        (user_id, username)
    )
    conn.commit()
    conn.close()

def add_post(user_id, content, username, status='🕐 На модерации'):
    conn = get_db_connection()
    cur = conn.cursor()
    cur.execute(
        'INSERT INTO posts (user_id, content, approval_status) VALUES (?, ?, ?)',
        (user_id, content, status)
    )
    post_id = cur.lastrowid
    conn.commit()
    conn.close()

    send_post_to_admins(post_id, user_id, content, username)
    return post_id

def send_post_to_admins(post_id, user_id, content, username):
    kb = types.InlineKeyboardMarkup()
    btm1 = types.InlineKeyboardButton(text="✅ Одобрить", callback_data=f'approve_{post_id}')
    btm2 = types.InlineKeyboardButton(text="❌ Отклонить", callback_data=f'reject_{post_id}')
    kb.add(btm1, btm2)
    for admin_id in ADMIN_IDS:
        try:
            text = f"👤 Новая заявка на публикацию #post_{post_id}\n\nАвтор: [@{username}](tg://user?id={user_id}) (ID: {user_id})\n\nСодержание:\n————————————\n{content}\n————————————"
            bot.send_message(admin_id, text, reply_markup=kb)
        except:
            pass

def get_user_posts(user_id):
    conn = get_db_connection()
    cur = conn.cursor()
    cur.execute(
        'SELECT * FROM posts WHERE user_id = ? ORDER BY post_id DESC',
        (user_id,)
    )
    posts = cur.fetchall()
    conn.close()
    return posts

def get_post_data(post_id):
    conn = get_db_connection()
    cur = conn.cursor()
    cur.execute(
        'SELECT user_id, content FROM posts WHERE post_id = ?',
        (post_id,)
    )
    result = cur.fetchone()
    conn.close()
    return dict(result) if result else None

bot.polling()