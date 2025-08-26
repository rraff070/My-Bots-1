import telebot

# Замените TOKEN на ваш токен, полученный от BotFather
TOKEN = 'Ваш токен'

# Создаем экземпляр бота
bot = telebot.TeleBot(TOKEN)

# Обработчик для входящих сообщений
@bot.message_handler(content_types=['text'])
def send_echo(message):
    bot.reply_to(message, message.text)

# Запуск бота
bot.polling()

