"""Команда /start — приветствие."""

import telebot
from keyboards.keys import menu


def register(bot: telebot.TeleBot):

    @bot.message_handler(commands=["start"])
    def cmd_start(msg: telebot.types.Message):
        bot.send_message(
            msg.chat.id,
            f"Добро пожаловать, {msg.from_user.first_name}! 🙌\n\n"
            "Здесь ты можешь вести личные заметки.\n"
            "Всё хранится прямо на сервере — никаких лишних сервисов.\n\n"
            "Выбери нужное действие 👇",
            reply_markup=menu()
        )
