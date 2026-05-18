"""Все клавиатуры бота."""

from telebot.types import (
    ReplyKeyboardMarkup, KeyboardButton,
    InlineKeyboardMarkup, InlineKeyboardButton
)


def menu() -> ReplyKeyboardMarkup:
    kb = ReplyKeyboardMarkup(resize_keyboard=True, row_width=2)
    kb.add(
        KeyboardButton("🗒 Все заметки"),
        KeyboardButton("📝 Добавить"),
        KeyboardButton("📌 Изменить заметку"),
        KeyboardButton("🗑️ Убрать заметку"),
        KeyboardButton("📖 Справка"),
    )
    return kb


def back() -> ReplyKeyboardMarkup:
    kb = ReplyKeyboardMarkup(resize_keyboard=True)
    kb.add(KeyboardButton("⬅️ Отмена"))
    return kb


def pick_note(notes: list, prefix: str) -> InlineKeyboardMarkup:
    kb = InlineKeyboardMarkup(row_width=1)
    for note in notes:
        kb.add(InlineKeyboardButton(
            f"• {note['title']}",
            callback_data=f"{prefix}#{note['id']}"
        ))
    return kb


def pick_field(note_id: int) -> InlineKeyboardMarkup:
    kb = InlineKeyboardMarkup()
    kb.row(
        InlineKeyboardButton("✏️ Название", callback_data=f"field#title#{note_id}"),
        InlineKeyboardButton("📄 Текст",    callback_data=f"field#text#{note_id}")
    )
    kb.add(InlineKeyboardButton("⬅️ Отмена", callback_data="field#cancel"))
    return kb


def sure(note_id: int) -> InlineKeyboardMarkup:
    kb = InlineKeyboardMarkup()
    kb.row(
        InlineKeyboardButton("✅ Удалить",  callback_data=f"sure#yes#{note_id}"),
        InlineKeyboardButton("❌ Отмена",  callback_data="sure#no")
    )
    return kb
