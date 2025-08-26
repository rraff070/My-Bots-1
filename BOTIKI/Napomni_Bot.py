import telebot
from telebot import types
from datetime import datetime, timedelta
import threading
import time

# Замените TOKEN на токен вашего бота от BotFather
TOKEN = 'ваш токен'

# Создать экземпляр бота
bot = telebot.TeleBot(TOKEN)

# Словарь для хранения напоминаний пользователей
user_reminders = {}


# Функция для создания главного меню
def create_main_keyboard():
    keyboard = types.ReplyKeyboardMarkup(resize_keyboard=True)
    keyboard.add(types.KeyboardButton("Добавить напоминание"))
    keyboard.add(types.KeyboardButton("Посмотреть напоминания"))
    return keyboard


# Функция для создания меню выбора способа добавления напоминания
def create_reminder_options():
    keyboard = types.ReplyKeyboardMarkup(resize_keyboard=True)
    keyboard.add(types.KeyboardButton("Ввод даты и времени вручную"))
    keyboard.add(types.KeyboardButton("Быстрое напоминание"))
    keyboard.add(types.KeyboardButton("Назад"))
    return keyboard


# Функция для создания меню выбора единицы времени для быстрых напоминаний
def create_time_unit_keyboard():
    keyboard = types.ReplyKeyboardMarkup(resize_keyboard=True)
    keyboard.add(types.KeyboardButton("Минута"), types.KeyboardButton("Час"))
    keyboard.add(types.KeyboardButton("День"), types.KeyboardButton("Неделя"))
    keyboard.add(types.KeyboardButton("Месяц"), types.KeyboardButton("Назад"))
    return keyboard


# Функция для создания меню просмотра напоминаний
def create_view_reminders_keyboard():
    keyboard = types.ReplyKeyboardMarkup(resize_keyboard=True)
    keyboard.add(types.KeyboardButton("Удалить напоминание"))
    keyboard.add(types.KeyboardButton("Назад"))
    return keyboard


# Функция для создания меню после срабатывания напоминания
def create_post_reminder_keyboard():
    keyboard = types.ReplyKeyboardMarkup(resize_keyboard=True)
    keyboard.add(types.KeyboardButton("Напомнить снова"))
    keyboard.add(types.KeyboardButton("Как сделать напоминалку"))
    keyboard.add(types.KeyboardButton("Назад"))
    return keyboard


# Обработка команды /start
@bot.message_handler(commands=['start'])
def start(message):
    bot.send_message(chat_id=message.chat.id, text='Добро пожаловать! Выберите действие:',
                     reply_markup=create_main_keyboard())


# Обработка кнопки "Добавить напоминание"
@bot.message_handler(func=lambda message: message.text == "Добавить напоминание")
def add_reminder(message):
    bot.send_message(chat_id=message.chat.id, text='Выберите способ добавления напоминания:',
                     reply_markup=create_reminder_options())


# Обработка выбора "Ввод даты и времени вручную"
@bot.message_handler(func=lambda message: message.text == "Ввод даты и времени вручную")
def manual_input(message):
    bot.send_message(chat_id=message.chat.id, text='Введите дату в формате: ГГГГ-ММ-ДД (например, 2025-07-11)')
    bot.register_next_step_handler(message, process_reminder_date)


def process_reminder_date(message):
    if message.text == "Назад":
        bot.send_message(chat_id=message.chat.id, text='Возвращаемся в главное меню...',
                         reply_markup=create_main_keyboard())
        return
    try:
        reminder_date = datetime.strptime(message.text, '%Y-%m-%d').date()
        bot.send_message(chat_id=message.chat.id, text='Введите время в формате: ЧЧ:ММ (например, 15:30)')
        bot.register_next_step_handler(message, process_reminder_time, reminder_date)
    except ValueError:
        bot.send_message(chat_id=message.chat.id, text='Неверный формат даты. Попробуйте снова.')
        bot.register_next_step_handler(message, process_reminder_date)


def process_reminder_time(message, reminder_date):
    if message.text == "Назад":
        bot.send_message(chat_id=message.chat.id, text='Возвращаемся в главное меню...',
                         reply_markup=create_main_keyboard())
        return
    try:
        reminder_time = datetime.strptime(message.text, '%H:%M').time()
        reminder_datetime = datetime.combine(reminder_date, reminder_time)
        bot.send_message(chat_id=message.chat.id, text='Введите текст напоминания:')
        bot.register_next_step_handler(message, process_reminder_text, reminder_datetime)
    except ValueError:
        bot.send_message(chat_id=message.chat.id, text='Неверный формат времени. Попробуйте снова.')
        bot.register_next_step_handler(message, process_reminder_time, reminder_date)


def process_reminder_text(message, reminder_datetime):
    if message.text == "Назад":
        bot.send_message(chat_id=message.chat.id, text='Возвращаемся в главное меню...',
                         reply_markup=create_main_keyboard())
        return
    reminder_text = message.text
    user_id = message.chat.id
    if user_id not in user_reminders:
        user_reminders[user_id] = []

    user_reminders[user_id].append((reminder_datetime, reminder_text))
    bot.send_message(chat_id=user_id,
                     text=f'Напоминание добавлено: "{reminder_text}" на {reminder_datetime.strftime("%Y-%m-%d %H:%M")}')

    # Запустить поток для ожидания напоминания
    threading.Thread(target=wait_for_reminder, args=(user_id, reminder_datetime, reminder_text)).start()

    # Вернуться в главное меню
    bot.send_message(chat_id=user_id, text='Возвращаемся в главное меню...', reply_markup=create_main_keyboard())


# Обработка выбора "Быстрое напоминание"
@bot.message_handler(func=lambda message: message.text == "Быстрое напоминание")
def quick_reminder(message):
    bot.send_message(chat_id=message.chat.id, text='Выберите единицу времени:',
                     reply_markup=create_time_unit_keyboard())
    bot.register_next_step_handler(message, process_time_unit)


def process_time_unit(message):
    if message.text == "Назад":
        bot.send_message(chat_id=message.chat.id, text='Возвращаемся в главное меню...',
                         reply_markup=create_main_keyboard())
        return
    if message.text in ["Минута", "Час", "День", "Неделя", "Месяц"]:
        bot.send_message(chat_id=message.chat.id, text=f'Введите количество {message.text.lower()}:')
        bot.register_next_step_handler(message, process_time_value, message.text)
    else:
        bot.send_message(chat_id=message.chat.id, text='Пожалуйста, выберите единицу времени из предложенных.')
        bot.register_next_step_handler(message, process_time_unit)


def process_time_value(message, time_unit):
    if message.text == "Назад":
        bot.send_message(chat_id=message.chat.id, text='Возвращаемся в главное меню...',
                         reply_markup=create_main_keyboard())
        return
    try:
        value = int(message.text)
        if value <= 0:
            raise ValueError("Значение должно быть больше 0")
        now = datetime.now()
        if time_unit == "Минута":
            reminder_datetime = now + timedelta(minutes=value)
        elif time_unit == "Час":
            reminder_datetime = now + timedelta(hours=value)
        elif time_unit == "День":
            reminder_datetime = now + timedelta(days=value)
        elif time_unit == "Неделя":
            reminder_datetime = now + timedelta(weeks=value)
        elif time_unit == "Месяц":
            reminder_datetime = now + timedelta(days=value * 30)  # Приблизить месяцы к 30 дням
        bot.send_message(chat_id=message.chat.id, text='Введите текст напоминания:')
        bot.register_next_step_handler(message, process_reminder_text, reminder_datetime)
    except ValueError:
        bot.send_message(chat_id=message.chat.id, text='Пожалуйста, введите положительное число.')
        bot.register_next_step_handler(message, process_time_value, time_unit)


# Функция для ожидания напоминания и отправки уведомления
def wait_for_reminder(user_id, reminder_datetime, reminder_text):
    while datetime.now() < reminder_datetime:
        time.sleep(10)  # Проверять каждые 10 секунд
    bot.send_message(chat_id=user_id, text=f'Напоминание: {reminder_text}')
    # Удалить напоминание после его срабатывания
    if user_id in user_reminders:
        user_reminders[user_id] = [(dt, txt) for dt, txt in user_reminders[user_id] if
                                   dt != reminder_datetime or txt != reminder_text]
    # Показать меню после срабатывания напоминания
    bot.send_message(chat_id=user_id, text='Что вы хотите сделать дальше?',
                     reply_markup=create_post_reminder_keyboard())


# Обработка кнопки "Посмотреть напоминания"
@bot.message_handler(func=lambda message: message.text == "Посмотреть напоминания")
def view_reminders(message):
    user_id = message.chat.id
    reminders = user_reminders.get(user_id, [])
    if not reminders:
        bot.send_message(chat_id=user_id, text='У вас нет активных напоминаний.')
    else:
        response = "Ваши напоминания:\n"
        for i, (reminder_time, reminder_text) in enumerate(reminders):
            response += f"{i + 1}. {reminder_text} на {reminder_time.strftime('%Y-%m-%d %H:%M')}\n"
        bot.send_message(chat_id=user_id, text=response)

    # Показать меню просмотра напоминаний
    bot.send_message(chat_id=user_id, text='Выберите действие:', reply_markup=create_view_reminders_keyboard())


# Обработка кнопки "Удалить напоминание"
@bot.message_handler(func=lambda message: message.text == "Удалить напоминание")
def delete_reminder(message):
    user_id = message.chat.id
    reminders = user_reminders.get(user_id, [])
    if not reminders:
        bot.send_message(chat_id=user_id, text='У вас нет активных напоминаний.')
        bot.send_message(chat_id=user_id, text='Возвращаемся в главное меню...', reply_markup=create_main_keyboard())
        return

    response = "Выберите номер напоминания для удаления:\n"
    for i, (reminder_time, reminder_text) in enumerate(reminders):
        response += f"{i + 1}. {reminder_text} на {reminder_time.strftime('%Y-%m-%d %H:%M')}\n"

    bot.send_message(chat_id=user_id, text=response)
    bot.register_next_step_handler(message, process_delete_reminder, reminders)


def process_delete_reminder(message, reminders):
    if message.text == "Назад":
        bot.send_message(chat_id=message.chat.id, text='Возвращаемся в главное меню...',
                         reply_markup=create_main_keyboard())
        return
    try:
        reminder_index = int(message.text) - 1
        if 0 <= reminder_index < len(reminders):
            removed = reminders[reminder_index]
            user_reminders[message.chat.id].remove(removed)
            bot.send_message(chat_id=message.chat.id, text='Напоминание удалено.')
        else:
            bot.send_message(chat_id=message.chat.id, text='Неверный номер. Попробуйте снова.')
            bot.register_next_step_handler(message, process_delete_reminder, reminders)
    except ValueError:
        bot.send_message(chat_id=message.chat.id, text='Пожалуйста, введите номер напоминания.')
        bot.register_next_step_handler(message, process_delete_reminder, reminders)

    # Вернуться в меню просмотра напоминаний
    bot.send_message(chat_id=message.chat.id, text='Возвращаемся в меню просмотра напоминаний...',
                     reply_markup=create_view_reminders_keyboard())


# Обработка кнопки "Назад"
@bot.message_handler(func=lambda message: message.text == "Назад")
def go_back(message):
    bot.send_message(chat_id=message.chat.id, text='Возвращаемся в главное меню...',
                     reply_markup=create_main_keyboard())


# Обработка кнопки "Напомнить снова"
@bot.message_handler(func=lambda message: message.text == "Напомнить снова")
def remind_again(message):
    bot.send_message(chat_id=message.chat.id, text='Выберите способ добавления напоминания:',
                     reply_markup=create_reminder_options())


# Обработка кнопки "Как сделать напоминалку"
@bot.message_handler(func=lambda message: message.text == "Как сделать напоминалку")
def how_to_remind(message):
    bot.send_message(chat_id=message.chat.id,
                     text='Чтобы создать напоминание, выберите "Добавить напоминание" в главном меню, затем выберите "Ввод даты и времени вручную" или "Быстрое напоминание".')
    bot.send_message(chat_id=message.chat.id, text='Возвращаемся в главное меню...',
                     reply_markup=create_main_keyboard())


# Запустить бота

bot.polling()
