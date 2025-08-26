import telebot
import sqlite3
from telebot import types

# Инициализация бота
API_TOKEN = 'Ваш токен'
bot = telebot.TeleBot(API_TOKEN)

# Состояния
STATE_MAIN_MENU = 0
STATE_ADD_MEME_TITLE = 1
STATE_ADD_MEME_DESCRIPTION = 2
STATE_ADD_MEME_PHOTO = 3
STATE_DELETE_MEME = 4

# Список администраторов
ADMIN_USERS = ['ваш юз']

# Словарь для хранения состояний пользователей и временных данных
user_states = {}
user_data = {}

# Инициализация базы данных
def init_db():
    conn = sqlite3.connect('memes.db')
    cursor = conn.cursor()
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS memes (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            title TEXT NOT NULL,
            description TEXT NOT NULL,
            photo TEXT NOT NULL,  -- Хранит file_id для фото или GIF
            author TEXT NOT NULL,
            is_deleted INTEGER DEFAULT 0
        )
    ''')
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS users (
            username TEXT PRIMARY KEY,
            memes_count INTEGER DEFAULT 0
        )
    ''')
    conn.commit()
    conn.close()

# Создание главного меню
def get_main_menu(is_admin=False):
    markup = types.ReplyKeyboardMarkup(resize_keyboard=True)
    markup.add(types.KeyboardButton("Все мемы"), types.KeyboardButton("Добавить мем"), types.KeyboardButton("Рейтинг пользователей"))
    return markup

# Сохранение мема
def save_meme(title, description, media_id, author):
    conn = sqlite3.connect('memes.db')
    cursor = conn.cursor()
    cursor.execute('INSERT INTO memes (title, description, photo, author) VALUES (?, ?, ?, ?)',
                   (title, description, media_id, author))
    conn.commit()
    conn.close()

# Обновление счетчика мемов пользователя
def update_user_count(username, increment=1):
    conn = sqlite3.connect('memes.db')
    cursor = conn.cursor()
    cursor.execute('INSERT INTO users (username, memes_count) VALUES (?, ?) ON CONFLICT(username) DO UPDATE SET memes_count = memes_count + ?',
                   (username, increment, increment))
    conn.commit()
    conn.close()

# Обработка добавления мема: шаг с названием
def process_title_step(message):
    if message.text == "Назад":
        start(message)
        return
    user_data[message.chat.id] = {"title": message.text}
    user_states[message.chat.id] = STATE_ADD_MEME_DESCRIPTION
    markup = types.ReplyKeyboardMarkup(resize_keyboard=True)
    markup.add(types.KeyboardButton("Назад"))
    msg = bot.send_message(message.chat.id, "Введите описание мема:", reply_markup=markup)
    bot.register_next_step_handler(msg, process_description_step)

# Обработка добавления мема: шаг с описанием
def process_description_step(message):
    if message.text == "Назад":
        start(message)
        return
    user_data[message.chat.id]["description"] = message.text
    user_states[message.chat.id] = STATE_ADD_MEME_PHOTO
    markup = types.ReplyKeyboardMarkup(resize_keyboard=True)
    markup.add(types.KeyboardButton("Назад"))
    msg = bot.send_message(message.chat.id, "Пожалуйста, отправьте фото или GIF мема (форматы: JPG, JPEG, PNG, GIF). Используйте кнопку 'Фото' или 'GIF'.", reply_markup=markup)
    bot.register_next_step_handler(msg, process_photo_step)

# Обработка фото или GIF для добавления мема
def process_photo_step(message):
    if message.text == "Назад":
        start(message)
        return
    if not (message.photo or message.animation or (message.document and message.document.mime_type in ['image/jpeg', 'image/png', 'image/gif'])):
        markup = types.ReplyKeyboardMarkup(resize_keyboard=True)
        markup.add(types.KeyboardButton("Назад"))
        bot.send_message(message.chat.id, "Пожалуйста, отправьте фото или GIF мема (форматы: JPG, JPEG, PNG, GIF).", reply_markup=markup)
        return  # No need to re-register handler here; user will retry

    media_id = None
    if message.photo:
        media_id = message.photo[-1].file_id
    elif message.animation:
        media_id = message.animation.file_id
    elif message.document:
        media_id = message.document.file_id

    author = message.from_user.username if message.from_user.username else message.from_user.first_name
    if author.startswith('@'):
        author = author[1:]
    try:
        title = user_data[message.chat.id]["title"]
        description = user_data[message.chat.id]["description"]
    except KeyError:
        bot.send_message(message.chat.id, "Ошибка: данные мема не найдены. Пожалуйста, начните добавление мема заново.")
        start(message)
        return

    if media_id:
        save_meme(title, description, media_id, author)
        update_user_count(author, 1)
        bot.send_message(message.chat.id, f"Мем (фото или GIF) добавлен успешно!")
        del user_data[message.chat.id]
        start(message)
    else:
        bot.send_message(message.chat.id, "Ошибка при обработке мема. Попробуйте еще раз.")

# Команда /start
@bot.message_handler(commands=['start'])
def start(message):
    user_states[message.chat.id] = STATE_MAIN_MENU
    if message.chat.id in user_data:
        del user_data[message.chat.id]  # Очистка временных данных
    markup = get_main_menu(message.from_user.username in ADMIN_USERS)
    bot.send_message(message.chat.id, "Добро пожаловать! Выберите действие:", reply_markup=markup)

# Обработка сообщений
@bot.message_handler(func=lambda message: True)
def handle_message(message):
    state = user_states.get(message.chat.id, STATE_MAIN_MENU)

    if state == STATE_MAIN_MENU:
        if message.text == "Все мемы":
            list_memes(message)
        elif message.text == "Добавить мем":
            user_states[message.chat.id] = STATE_ADD_MEME_TITLE
            markup = types.ReplyKeyboardMarkup(resize_keyboard=True)
            markup.add(types.KeyboardButton("Назад"))
            msg = bot.send_message(message.chat.id, "Введите название мема:", reply_markup=markup)
            bot.register_next_step_handler(msg, process_title_step)
        elif message.text == "Рейтинг пользователей":
            show_rating(message)
        elif message.text == "Назад":
            start(message)
        elif message.text == "Удалить":
            if not message.from_user.username or message.from_user.username not in ADMIN_USERS:
                bot.send_message(message.chat.id, "Извините, у вас нет прав для удаления мемов.")
                return
            user_states[message.chat.id] = STATE_DELETE_MEME
            markup = types.ReplyKeyboardMarkup(resize_keyboard=True)
            markup.add(types.KeyboardButton("Назад"))
            msg = bot.send_message(message.chat.id, "Введите ID мема для удаления:", reply_markup=markup)
            bot.register_next_step_handler(msg, process_delete_meme)
        else:
            bot.send_message(message.chat.id, "Пожалуйста, выберите действие из меню.")

    elif state == STATE_ADD_MEME_TITLE:
        process_title_step(message)

    elif state == STATE_ADD_MEME_DESCRIPTION:
        process_description_step(message)

    elif state == STATE_ADD_MEME_PHOTO:
        process_photo_step(message)

    elif state == STATE_DELETE_MEME:
        process_delete_meme(message)

# Обработка ввода ID мема для удаления
def process_delete_meme(message):
    if message.text == "Назад":
        start(message)
        return
    if not message.from_user.username or message.from_user.username not in ADMIN_USERS:
        bot.send_message(message.chat.id, "Извините, у вас нет прав для удаления мемов.")
        start(message)
        return

    try:
        meme_id = int(message.text)
        conn = sqlite3.connect('memes.db')
        cursor = conn.cursor()
        cursor.execute('SELECT author FROM memes WHERE id = ? AND is_deleted = 0', (meme_id,))
        result = cursor.fetchone()
        if result:
            author = result[0]
            cursor.execute('UPDATE memes SET is_deleted = 1 WHERE id = ?', (meme_id,))
            conn.commit()
            update_user_count(author, -1)
            bot.send_message(message.chat.id, f"Мем с ID {meme_id} успешно удален.")
        else:
            bot.send_message(message.chat.id, "Мем с указанным ID не найден.")
        conn.close()
        start(message)
    except ValueError:
        markup = types.ReplyKeyboardMarkup(resize_keyboard=True)
        markup.add(types.KeyboardButton("Назад"))
        msg = bot.send_message(message.chat.id, "Пожалуйста, введите числовой ID мема:", reply_markup=markup)
        bot.register_next_step_handler(msg, process_delete_meme)
    except Exception as e:
        bot.send_message(message.chat.id, f"Ошибка при удалении мема: {str(e)}")
        start(message)

# Команда для отображения рейтинга
def show_rating(message):
    conn = sqlite3.connect('memes.db')
    cursor = conn.cursor()
    cursor.execute('SELECT username, memes_count FROM users ORDER BY memes_count DESC')
    users = cursor.fetchall()
    conn.close()

    markup = types.ReplyKeyboardMarkup(resize_keyboard=True)
    markup.add(types.KeyboardButton("Назад"))
    if users:
        response = "Рейтинг пользователей:\n"
        for user in users:
            response += f"@{user[0]}: {user[1]} мемов\n"
        bot.send_message(message.chat.id, response, reply_markup=markup)
    else:
        bot.send_message(message.chat.id, "Нет данных о пользователях.", reply_markup=markup)

# Команда для отображения мемов
def list_memes(message):
    conn = sqlite3.connect('memes.db')
    cursor = conn.cursor()
    cursor.execute('SELECT id, title, description, author, photo FROM memes WHERE is_deleted = 0')
    memes = cursor.fetchall()
    conn.close()

    if memes:
        markup = types.ReplyKeyboardMarkup(resize_keyboard=True)
        markup.add(types.KeyboardButton("Назад"))
        if message.from_user.username in ADMIN_USERS:
            markup.add(types.KeyboardButton("Удалить"))
        for meme in memes:
            caption = f"ID: {meme[0]}\nНазвание: **{meme[1]}**\nОписание: {meme[2]}\nАвтор: @{meme[3]}"
            try:
                bot.send_photo(message.chat.id, meme[4], caption=caption, reply_markup=markup)
            except Exception:
                try:
                    bot.send_animation(message.chat.id, meme[4], caption=caption, reply_markup=markup)
                except Exception as e:
                    bot.send_message(message.chat.id, f"Ошибка при отправке мема ID {meme[0]}: {str(e)}", reply_markup=markup)
        bot.send_message(message.chat.id, "Выберите действие:", reply_markup=markup)
    else:
        markup = types.ReplyKeyboardMarkup(resize_keyboard=True)
        markup.add(types.KeyboardButton("Назад"))
        if message.from_user.username in ADMIN_USERS:
            markup.add(types.KeyboardButton("Удалить"))
        bot.send_message(message.chat.id, "Нет доступных мемов.", reply_markup=markup)

# Запуск бота
if __name__ == '__main__':
    init_db()

    bot.polling(none_stop=True)

