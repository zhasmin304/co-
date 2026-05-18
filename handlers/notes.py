"""
Обработчики заметок: просмотр, добавление, редактирование, удаление.
"""

import telebot
from keyboards.keys import menu, back, pick_note, pick_field, sure
from utils import db

# Текущий шаг пользователя: { chat_id: {"step": ..., ...} }
_ctx: dict[int, dict] = {}


def register(bot: telebot.TeleBot):

    # ── Просмотр всех заметок ────────────────────────────────────────────────

    @bot.message_handler(func=lambda m: m.text == "🗒 Все заметки")
    def show_all(msg: telebot.types.Message):
        notes = db.fetch_all()
        if not notes:
            bot.send_message(msg.chat.id, "Заметок пока нет. Добавь первую! 📝", reply_markup=menu())
            return

        bot.send_message(
            msg.chat.id,
            f"Сохранено заметок: {len(notes)}\nНажми на любую чтобы прочитать:",
            reply_markup=pick_note(notes, prefix="read")
        )

    @bot.callback_query_handler(func=lambda c: c.data.startswith("read#"))
    def read_note(call: telebot.types.CallbackQuery):
        note_id = int(call.data.split("#")[1])
        note = db.fetch_by_id(note_id)
        bot.answer_callback_query(call.id)

        if not note:
            bot.send_message(call.message.chat.id, "Заметка не найдена 🤷")
            return

        bot.send_message(
            call.message.chat.id,
            f"📌 {note['title']}\n\n"
            f"{note['text']}\n\n"
            f"🗓 {note['created_at']}"
        )

    # ── Добавление заметки ───────────────────────────────────────────────────

    @bot.message_handler(func=lambda m: m.text == "📝 Добавить")
    def add_start(msg: telebot.types.Message):
        _ctx[msg.chat.id] = {"step": "add_title"}
        bot.send_message(msg.chat.id, "Придумай название для заметки:", reply_markup=back())

    # ── Удаление заметки ─────────────────────────────────────────────────────

    @bot.message_handler(func=lambda m: m.text == "🗑️ Убрать заметку")
    def remove_start(msg: telebot.types.Message):
        notes = db.fetch_all()
        if not notes:
            bot.send_message(msg.chat.id, "Удалять нечего 🙂", reply_markup=menu())
            return
        bot.send_message(msg.chat.id, "Какую заметку удалить?", reply_markup=pick_note(notes, prefix="del"))

    @bot.callback_query_handler(func=lambda c: c.data.startswith("del#"))
    def remove_ask(call: telebot.types.CallbackQuery):
        note_id = int(call.data.split("#")[1])
        note = db.fetch_by_id(note_id)
        bot.answer_callback_query(call.id)

        if not note:
            bot.send_message(call.message.chat.id, "Заметка не найдена 🤷")
            return

        bot.send_message(
            call.message.chat.id,
            f"Точно удалить «{note['title']}»?",
            reply_markup=sure(note_id)
        )

    @bot.callback_query_handler(func=lambda c: c.data.startswith("sure#yes#"))
    def remove_confirm(call: telebot.types.CallbackQuery):
        note_id = int(call.data.split("#")[2])
        db.delete(note_id)
        bot.answer_callback_query(call.id, "Удалено")
        bot.send_message(call.message.chat.id, "Заметка удалена ✅", reply_markup=menu())

    @bot.callback_query_handler(func=lambda c: c.data == "sure#no")
    def remove_cancel(call: telebot.types.CallbackQuery):
        bot.answer_callback_query(call.id, "Отменено")
        bot.send_message(call.message.chat.id, "Оставляем как есть 👌", reply_markup=menu())

    # ── Редактирование заметки ───────────────────────────────────────────────

    @bot.message_handler(func=lambda m: m.text == "📌 Изменить заметку")
    def edit_start(msg: telebot.types.Message):
        notes = db.fetch_all()
        if not notes:
            bot.send_message(msg.chat.id, "Нечего редактировать 🙂", reply_markup=menu())
            return
        bot.send_message(msg.chat.id, "Какую заметку изменить?", reply_markup=pick_note(notes, prefix="edit"))

    @bot.callback_query_handler(func=lambda c: c.data.startswith("edit#"))
    def edit_pick(call: telebot.types.CallbackQuery):
        note_id = int(call.data.split("#")[1])
        note = db.fetch_by_id(note_id)
        bot.answer_callback_query(call.id)

        if not note:
            bot.send_message(call.message.chat.id, "Заметка не найдена 🤷")
            return

        bot.send_message(
            call.message.chat.id,
            f"«{note['title']}» — что меняем?",
            reply_markup=pick_field(note_id)
        )

    @bot.callback_query_handler(func=lambda c: c.data.startswith("field#title#"))
    def edit_title(call: telebot.types.CallbackQuery):
        note_id = int(call.data.split("#")[2])
        _ctx[call.message.chat.id] = {"step": "new_title", "note_id": note_id}
        bot.answer_callback_query(call.id)
        bot.send_message(call.message.chat.id, "Напиши новое название:", reply_markup=back())

    @bot.callback_query_handler(func=lambda c: c.data.startswith("field#text#"))
    def edit_text(call: telebot.types.CallbackQuery):
        note_id = int(call.data.split("#")[2])
        _ctx[call.message.chat.id] = {"step": "new_text", "note_id": note_id}
        bot.answer_callback_query(call.id)
        bot.send_message(call.message.chat.id, "Напиши новый текст:", reply_markup=back())

    @bot.callback_query_handler(func=lambda c: c.data == "field#cancel")
    def edit_cancel(call: telebot.types.CallbackQuery):
        bot.answer_callback_query(call.id, "Отменено")
        bot.send_message(call.message.chat.id, "Ничего не меняем.", reply_markup=menu())

    # ── Обработка текстового ввода ───────────────────────────────────────────

    @bot.message_handler(func=lambda m: True)
    def handle_text(msg: telebot.types.Message):
        chat_id = msg.chat.id
        text = msg.text or ""

        # Кнопка отмены
        if text == "⬅️ Отмена":
            _ctx.pop(chat_id, None)
            bot.send_message(chat_id, "Действие отменено.", reply_markup=menu())
            return

        ctx = _ctx.get(chat_id)

        if not ctx:
            bot.send_message(chat_id, "Используй кнопки меню 👇", reply_markup=menu())
            return

        step = ctx["step"]

        # Шаг 1 — название новой заметки
        if step == "add_title":
            if not text.strip():
                bot.send_message(chat_id, "Название не может быть пустым, попробуй ещё раз:")
                return
            _ctx[chat_id] = {"step": "add_text", "title": text}
            bot.send_message(chat_id, f"Название: «{text}»\n\nТеперь напиши текст заметки:")

        # Шаг 2 — текст новой заметки
        elif step == "add_text":
            if not text.strip():
                bot.send_message(chat_id, "Текст не может быть пустым, попробуй ещё раз:")
                return
            note = db.insert(title=ctx["title"], text=text)
            _ctx.pop(chat_id, None)
            bot.send_message(
                chat_id,
                f"Заметка сохранена ✅\n\n📌 {note['title']}\n{note['text']}",
                reply_markup=menu()
            )

        # Шаг 3 — новое название при редактировании
        elif step == "new_title":
            if not text.strip():
                bot.send_message(chat_id, "Название не может быть пустым:")
                return
            db.patch_title(ctx["note_id"], text)
            _ctx.pop(chat_id, None)
            bot.send_message(chat_id, f"Название обновлено: «{text}» ✅", reply_markup=menu())

        # Шаг 4 — новый текст при редактировании
        elif step == "new_text":
            if not text.strip():
                bot.send_message(chat_id, "Текст не может быть пустым:")
                return
            db.patch_text(ctx["note_id"], text)
            _ctx.pop(chat_id, None)
            bot.send_message(chat_id, "Текст заметки обновлён ✅", reply_markup=menu())
