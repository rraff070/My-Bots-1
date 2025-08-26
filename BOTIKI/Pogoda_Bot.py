import telebot
import requests
import json

# Замените TOKEN на ваш токен, полученный от BotFather
TOKEN = 'ваш токен'

# API-ключ для OpenWeatherMap
API_KEY = 'ваш токен'

# Создаем экземпляр бота
bot = telebot.TeleBot(TOKEN)


# Функция для получения погоды
def get_weather(city, region):
    try:
        # Формируем URL запроса
        url = f'http://api.openweathermap.org/data/2.5/weather?q={city},{region}&appid={API_KEY}&units=metric&lang=ru'

        # Отправляем запрос и получаем ответ
        response = requests.get(url)

        # Проверяем, что запрос был успешным
        if response.status_code == 200:
            data = json.loads(response.text)

            # Извлекаем необходимые данные
            city_name = data['name']
            temperature = data['main']['temp']
            description = data['weather'][0]['description']

            # Формируем сообщение с погодой
            message = f'Погода в {city_name}:\nТемпература: {temperature}°C\nОписание: {description}'

            return message
        else:
            # Если запрос был неуспешным, возвращаем сообщение об ошибке
            return f'Ошибка при получении погоды. Код ошибки: {response.status_code}'
    except Exception as e:
        # Если возникло исключение, возвращаем сообщение об ошибке
        return f'Не удалось получить информацию о погоде. Ошибка: {str(e)}'


# Обработчик команды /start
@bot.message_handler(commands=['start'])
def start(message):
    bot.send_message(message.chat.id, 'Привет! Чтобы узнать погоду, отправьте мне сообщение в формате "Регион, Город".')


# Обработчик текстовых сообщений
@bot.message_handler(content_types=['text'])
def get_weather_by_location(message):
    # Разделяем сообщение на регион и город
    location = message.text.split(',')
    if len(location) == 2:
        region = location[0].strip()
        city = location[1].strip()

        # Получаем погоду и отправляем сообщение
        weather_message = get_weather(city, region)
        bot.send_message(message.chat.id, weather_message)
    else:
        bot.send_message(message.chat.id, 'Неверный формат. Отправьте сообщение в формате "Регион, Город".')


# Запускаем бота
bot.polling(none_stop=True, interval=0)

