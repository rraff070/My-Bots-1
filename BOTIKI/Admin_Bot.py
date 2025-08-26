import telebot
from telebot import types
import time
import random

# Создаем объект бота и токен
bot = telebot.TeleBot('Ваш токен')

# Словарь для хранения статистики чата
stats = {}

# Функция для создания главного меню
def create_main_keyboard():
    keyboard = types.ReplyKeyboardMarkup(resize_keyboard=True)
    keyboard.add(types.KeyboardButton("Начать: /start"), types.KeyboardButton("Помощь: /help"))
    keyboard.add(types.KeyboardButton("Статистика чата: /stats"), types.KeyboardButton("Моя статистика: /selfstat"))
    return keyboard

# Обработчик команды /start и кнопки "Начать: /start"
@bot.message_handler(commands=['start'])
@bot.message_handler(func=lambda message: message.text == "Начать: /start")
def start(message):
    bot.reply_to(message, (
        "👋 *Привет!* Я бот для управления чатом.\n"
        "Нажми на кнопку, чтобы отправить команду, или используй команды вручную.\n"
        "Для списка команд напиши /help."
    ), parse_mode='Markdown', reply_markup=create_main_keyboard())

# Обработчик команды /help и кнопки "Помощь: /help"
@bot.message_handler(commands=['help'])
@bot.message_handler(func=lambda message: message.text == "Помощь: /help")
def help(message):
    bot.reply_to(message, (
        "📋 *Доступные команды:*\n"
        "```\n"
        "/kick\n"
        "```\n"
        "/kick - Кикнуть пользователя (в ответ на его сообщение)\n"
        "```\n"
        "/mute\n"
        "```\n"
        "/mute - Замутить пользователя на определенное время (в ответ на его сообщение)\n"
        "```\n"
        "/unmute\n"
        "```\n"
        "/unmute - Размутить пользователя (в ответ на его сообщение)\n"
        "```\n"
        "/action\n"
        "```\n"
        "/action - Выполнить действие над пользователем (в ответ на его сообщение)\n"
        "```\n"
        "/stats\n"
        "```\n"
        "/stats - Показать статистику чата и рейтинг участников\n"
        "```\n"
        "/selfstat\n"
        "```\n"
        "/selfstat - Показать твою статистику\n"
        "Нажми на кнопку или введи команду вручную."
    ), parse_mode='Markdown', reply_markup=create_main_keyboard())

# Обработчик команды /kick
@bot.message_handler(commands=['kick'])
def kick_user(message):
    if message.reply_to_message:
        chat_id = message.chat.id
        user_id = message.reply_to_message.from_user.id
        user_status = bot.get_chat_member(chat_id, user_id).status
        if user_status == 'administrator' or user_status == 'creator':
            bot.reply_to(message, "🚫 Невозможно кикнуть администратора.", reply_markup=create_main_keyboard())
        else:
            try:
                bot.kick_chat_member(chat_id, user_id)
                bot.reply_to(message, f"✅ Пользователь @{message.reply_to_message.from_user.username or 'Unknown'} был кикнут.", reply_markup=create_main_keyboard())
            except Exception as e:
                bot.reply_to(message, f"❌ Ошибка: {str(e)}", reply_markup=create_main_keyboard())
    else:
        bot.reply_to(message, "ℹ️ Эта команда должна быть использована в ответ на сообщение пользователя, которого вы хотите кикнуть.", reply_markup=create_main_keyboard())

# Обработчик команды /mute
@bot.message_handler(commands=['mute'])
def mute_user(message):
    if message.reply_to_message:
        chat_id = message.chat.id
        user_id = message.reply_to_message.from_user.id
        user_status = bot.get_chat_member(chat_id, user_id).status
        if user_status == 'administrator' or user_status == 'creator':
            bot.reply_to(message, "🚫 Невозможно замутить администратора.", reply_markup=create_main_keyboard())
        else:
            duration = 60  # Значение по умолчанию - 60 минут
            args = message.text.split()[1:]
            if args:
                try:
                    duration = int(args[0])
                except ValueError:
                    bot.reply_to(message, "❌ Неправильный формат времени.", reply_markup=create_main_keyboard())
                    return
                if duration < 1:
                    bot.reply_to(message, "❌ Время должно быть положительным числом.", reply_markup=create_main_keyboard())
                    return
                if duration > 1440:
                    bot.reply_to(message, "❌ Максимальное время - 1 день.", reply_markup=create_main_keyboard())
                    return
            try:
                bot.restrict_chat_member(chat_id, user_id, until_date=time.time() + duration * 60)
                bot.reply_to(message, f"🔇 Пользователь @{message.reply_to_message.from_user.username or 'Unknown'} замучен на {duration} минут.", reply_markup=create_main_keyboard())
            except Exception as e:
                bot.reply_to(message, f"❌ Ошибка: {str(e)}", reply_markup=create_main_keyboard())
    else:
        bot.reply_to(message, "ℹ️ Эта команда должна быть использована в ответ на сообщение пользователя, которого вы хотите замутить.", reply_markup=create_main_keyboard())

# Обработчик команды /unmute
@bot.message_handler(commands=['unmute'])
def unmute_user(message):
    if message.reply_to_message:
        chat_id = message.chat.id
        user_id = message.reply_to_message.from_user.id
        try:
            bot.restrict_chat_member(chat_id, user_id, can_send_messages=True, can_send_media_messages=True, can_send_other_messages=True, can_add_web_page_previews=True)
            bot.reply_to(message, f"🔊 Пользователь @{message.reply_to_message.from_user.username or 'Unknown'} размучен.", reply_markup=create_main_keyboard())
        except Exception as e:
            bot.reply_to(message, f"❌ Ошибка: {str(e)}", reply_markup=create_main_keyboard())
    else:
        bot.reply_to(message, "ℹ️ Эта команда должна быть использована в ответ на сообщение пользователя, которого вы хотите размутить.", reply_markup=create_main_keyboard())

# Обработчик команды /stats и кнопки "Статистика чата: /stats"
@bot.message_handler(commands=['stats'])
@bot.message_handler(func=lambda message: message.text == "Статистика чата: /stats")
def chat_stats(message):
    chat_id = message.chat.id
    if chat_id not in stats or stats[chat_id]['total_messages'] == 0:
        bot.reply_to(message, "📉 Статистика чата пока пуста. Напишите что-нибудь, чтобы начать учет!", reply_markup=create_main_keyboard())
    else:
        total_messages = stats[chat_id]['total_messages']
        unique_users = len(stats[chat_id]['users'])
        # Формируем рейтинг пользователей
        ranking = sorted(stats[chat_id]['users'].items(), key=lambda x: x[1]['messages'], reverse=True)
        ranking_text = "*Рейтинг участников по количеству сообщений:*\n"
        for i, (user_id, data) in enumerate(ranking, 1):
            try:
                user = bot.get_chat_member(chat_id, user_id).user
                username = user.username or "Unknown"
                ranking_text += f"{i}. @{username}: `{data['messages']}` сообщений\n"
            except Exception:
                ranking_text += f"{i}. Неизвестный пользователь: `{data['messages']}` сообщений\n"
        bot.reply_to(message, (
            f"📊 *Статистика чата:*\n"
            f"Всего сообщений: '{total_messages}'\n"
            f"Уникальных пользователей: {unique_users}\n\n"
            f"{ranking_text}"
        ), parse_mode='Markdown', reply_markup=create_main_keyboard())

# Обработчик команды /selfstat и кнопки "Моя статистика: /selfstat"
@bot.message_handler(commands=['selfstat'])
@bot.message_handler(func=lambda message: message.text == "Моя статистика: /selfstat")
def user_stats(message):
    chat_id = message.chat.id
    user_id = message.from_user.id
    username = message.from_user.username or "Unknown"
    if chat_id not in stats or stats[chat_id]['total_messages'] == 0:
        bot.reply_to(message, "📉 Статистика чата пока пуста. Напишите что-нибудь, чтобы начать учет!", reply_markup=create_main_keyboard())
    else:
        if user_id not in stats[chat_id]['users']:
            bot.reply_to(message, f"@{username}, вы еще не отправляли сообщений в этом чате.", reply_markup=create_main_keyboard())
        else:
            user_messages = stats[chat_id]['users'][user_id]['messages']
            total_messages = stats[chat_id]['total_messages']
            percentage = round(user_messages / total_messages * 100, 2)
            bot.reply_to(message, (
                f"📈 *Статистика для @{username}:*\n"
                f"Сообщений: `{user_messages}`\n"
                f"Доля от всех сообщений: `{percentage}%`"
            ), parse_mode='Markdown', reply_markup=create_main_keyboard())

# Обработчик команды /action
@bot.message_handler(commands=['action'])
def action_command(message):
    if message.reply_to_message:
        bot.reply_to(message, "Что сделать с данным участником? (Напиши одно слово или 'Отмена')", reply_markup=types.ForceReply(selective=True))
        bot.register_next_step_handler(message, process_action, message.reply_to_message.from_user)
    else:
        bot.reply_to(message, "ℹ️ Эта команда должна быть использована в ответ на сообщение пользователя, с которым вы хотите выполнить действие.", reply_markup=create_main_keyboard())

# Функция для обработки введенного действия
def process_action(message, target_user):
    action = message.text.strip().lower()
    if action == "отмена":
        bot.reply_to(message, "Действие отменено.", reply_markup=create_main_keyboard())
        return
    if not action:
        bot.reply_to(message, "Пожалуйста, укажи действие (одно слово) или напиши 'Отмена'.", reply_markup=types.ForceReply(selective=True))
        bot.register_next_step_handler(message, process_action, target_user)
        return
    initiator_username = message.from_user.username or "Unknown"
    target_username = target_user.username or "Unknown"
    strength = round(random.uniform(0, 10), 1)
    bot.send_message(message.chat.id, f"🎭 @{initiator_username} {action} @{target_username} с силой +{strength}", reply_markup=create_main_keyboard())

bad_words = ['анкета', 'ссылка', 'уникальное предложение']

# Функция для проверки наличия запрещенных слов в сообщении
def check_message(message):
    text = message.text.lower()
    for word in bad_words:
        if word in text:
            return True
    return False

# Обработчик сообщений
@bot.message_handler(func=lambda message: True)
def handle_message(message):
    # Проверяем сообщение на наличие запрещенных слов
    if check_message(message):
        try:
            bot.kick_chat_member(message.chat.id, message.from_user.id)
            username = message.from_user.username or "Unknown"
            bot.send_message(message.chat.id, f"🚫 Пользователь @{username} удален из чата за использование запрещенных слов.", reply_markup=create_main_keyboard())
        except Exception as e:
            bot.send_message(message.chat.id, f"❌ Ошибка при попытке удалить пользователя: {str(e)}", reply_markup=create_main_keyboard())
    else:
        # Обновляем статистику чата
        chat_id = message.chat.id
        user_id = message.from_user.id
        if chat_id not in stats:
            stats[chat_id] = {'total_messages': 0, 'users': {}}
        if user_id not in stats[chat_id]['users']:
            stats[chat_id]['users'][user_id] = {'messages': 0}
        stats[chat_id]['total_messages'] += 1
        stats[chat_id]['users'][user_id]['messages'] += 1
        print(f"Сообщение от @{message.from_user.username or 'Unknown'}: {message.text}")

# Запускаем бота

bot.infinity_polling(none_stop=True)
