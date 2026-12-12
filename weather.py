import telebot
import os
import requests
import json
from telebot import types
user_city = {}

bot = telebot.TeleBot(os.environ["BOT_TOKEN"])
API = os.environ["WEATHER_API_KEY"]


@bot.message_handler(commands=['start'])
def start(message):
    bot.send_message(message.chat.id, 'Welcome! Write city name')


@bot.message_handler(content_types=['text'])
def weather(message):
    city = message.text.strip().lower()

    user_city[message.chat.id] = city

    markup = types.ReplyKeyboardMarkup(resize_keyboard=True)

    btn1 = types.KeyboardButton("C")
    btn2 = types.KeyboardButton("F")

    markup.add(btn1, btn2)

    msg = bot.send_message(message.chat.id, "Choose temperature unit:", reply_markup=markup)
    bot.register_next_step_handler(msg, unit)


@bot.message_handler(content_types=['text'])
def unit(message):
    city = user_city.get(message.chat.id)
    hide = types.ReplyKeyboardRemove()

    if not city:
        bot.send_message(message.chat.id, "Please type the city name again.", reply_markup=hide)
        return

    if message.text == "C":
        units, symbol = "metric", "°C"
    elif message.text == "F":
        units, symbol = "imperial", "°F"
    else:
        msg = bot.send_message(message.chat.id, "Please choose C or F.")
        bot.register_next_step_handler(msg, unit)
        return

    res = requests.get(
        "https://api.openweathermap.org/data/2.5/weather",
        params={"q": city, "appid": API, "units": units},
    )

    if res.status_code != 200:
        bot.send_message(message.chat.id, "Couldn't get the weather. Check the city name and try again.", reply_markup=hide)
        return

    data = res.json()
    bot.reply_to(message, f'Current weather in {city}: {data["main"]["temp"]}{symbol}', reply_markup=hide)
    bot.send_message(message.chat.id, "Write city name")




bot.polling(none_stop=True)