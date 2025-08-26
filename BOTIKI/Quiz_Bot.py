import telebot
from telebot import types

# Замените TOKEN на ваш токен, полученный от BotFather
TOKEN = 'ваш токен'

# Создаем экземпляр бота
bot = telebot.TeleBot(TOKEN)

# Список вопросов и ответов
questions = [
    {
        'question': 'Что такое RAM?',
        'answers': ['Оперативная память', 'Постоянная память', 'Графический процессор'],
        'correct': 0
    },
    {
        'question': 'Что такое HTTP?',
        'answers': ['Протокол передачи гипертекста', 'Язык программирования', 'Устройство ввода'],
        'correct': 0
    },
    {
        'question': 'Что такое GitHub?',
        'answers': ['Социальная сеть для разработчиков', 'Облачное хранилище файлов', 'Система контроля версий'],
        'correct': 2
    },
    {
        'question': 'Что такое Python?',
        'answers': ['Язык программирования', 'Устройство ввода', 'Операционная система'],
        'correct': 0
    },
    {
        'question': 'Что такое SQL?',
        'answers': ['Язык запросов к базам данных', 'Язык разметки гипертекста', 'Язык программирования'],
        'correct': 0
    }
]

# Словарь для хранения состояния пользователей
user_states = {}


# Функция для создания клавиатуры с вариантами ответов
def create_keyboard(answers):
    keyboard = types.ReplyKeyboardMarkup(resize_keyboard=True)
    for answer in answers:
        keyboard.add(types.KeyboardButton(answer))
    keyboard.add(types.KeyboardButton("Новая викторина"))  # Кнопка для начала викторины
    return keyboard


# Функция для обработки команды /start
@bot.message_handler(commands=['start'])
def start(message):
    # Отправляем приветственное сообщение и кнопку для начала викторины
    bot.send_message(chat_id=message.chat.id, text='Добро пожаловать! Нажмите "Новая викторина", чтобы начать.')
    keyboard = create_keyboard([])
    bot.send_message(chat_id=message.chat.id, text='Нажмите кнопку ниже:', reply_markup=keyboard)


# Функция для обработки нажатия кнопки "Новая викторина"
@bot.message_handler(func=lambda message: message.text == "Новая викторина")
def begin_quiz(message):
    user_states[message.chat.id] = {
        'score': 0,
        'question_index': 0
    }
    send_question(message)


# Функция для отправки вопроса
def send_question(message):
    user_state = user_states[message.chat.id]
    question_index = user_state['question_index']

    if question_index < len(questions):
        question = questions[question_index]
        keyboard = create_keyboard(question['answers'])
        bot.send_message(chat_id=message.chat.id, text=question['question'], reply_markup=keyboard)
    else:
        # Если все вопросы заданы, отправляем итоговое сообщение
        bot.send_message(chat_id=message.chat.id,
                         text=f'Викторина завершена! Вы ответили правильно на {user_state["score"]} из {len(questions)} вопросов.')
        del user_states[message.chat.id]  # Удаляем состояние пользователя


# Функция для обработки ответов пользователя
@bot.message_handler(func=lambda message: message.chat.id in user_states)
def answer(message):
    user_state = user_states[message.chat.id]
    question_index = user_state['question_index']
    question = questions[question_index]

    # Проверяем, правильный ли ответ
    if message.text == question['answers'][question['correct']]:
        user_state['score'] += 1  # Увеличиваем счетчик правильных ответов
        bot.send_message(chat_id=message.chat.id, text='Правильно! Вы молодец!')
    else:
        bot.send_message(chat_id=message.chat.id, text='Неправильно. Попробуйте следующий вопрос.')

    # Переходим к следующему вопросу
    user_state['question_index'] += 1
    send_question(message)


# Запуск бота
bot.polling()

