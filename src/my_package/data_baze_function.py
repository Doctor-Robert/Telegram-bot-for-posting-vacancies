import sqlite3

# Инициализация БД
def init_db():
    conn = sqlite3.connect("telegram_bot_for_vacancies.db")
    cur = conn.cursor()

    cur.execute('''
        CREATE TABLE IF NOT EXISTS users (
            user_id INTEGER PRIMARY KEY,
            username TEXT,
            admin TEXT DEFAULT 'no'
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

    cur.execute('''
        CREATE TABLE IF NOT EXISTS subscription (
            user_id INTEGER PRIMARY KEY UNIQUE,
            available_posts INTEGER DEFAULT 0,
            monthly_subscription_date TEXT,
            FOREIGN KEY (user_id) REFERENCES users (user_id)
        )
    ''')

    conn.commit()
    conn.close()

def get_db_connection():
    conn = sqlite3.connect('telegram_bot_for_vacancies.db')
    conn.row_factory = sqlite3.Row
    return conn

# Добавление пользователя в БД
def add_user(user_id, username):
    conn = get_db_connection()
    cur = conn.cursor()
    cur.execute(
        'INSERT OR IGNORE INTO users (user_id, username) VALUES (?, ?)',
        (user_id, username)
    )
    conn.commit()
    conn.close()
