"""Точка входа. Запускает бота."""

import telebot
from config import API_TOKEN
from handlers import start, help, notes

bot = telebot.TeleBot(API_TOKEN)

start.register(bot)
help.register(bot)
notes.register(bot)  # последним — ловит все остальные текстовые сообщения

if __name__ == "__main__":
    print("Бот запущен. Остановка — Ctrl+C")
    bot.infinity_polling()
