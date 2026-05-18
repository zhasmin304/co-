"""Справка."""

import telebot
from keyboards.keys import menu


def register(bot: telebot.TeleBot):

    @bot.message_handler(commands=["help"])
    @bot.message_handler(func=lambda m: m.text == "📖 Справка")
    def cmd_help(msg: telebot.types.Message):
        bot.send_message(
            msg.chat.id,
            "📖 Как пользоваться ботом:\n\n"
            "🗒 Все заметки — список того, что уже сохранено\n"
            "📝 Добавить — создать новую заметку\n"
            "📌 Изменить заметку — поправить название или текст\n"
            "🗑️ Убрать заметку — удалить ненужную\n\n"
            "Если что-то пошло не так — нажми «⬅️ Отмена».",
            reply_markup=menu()
        )
