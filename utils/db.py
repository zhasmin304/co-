"""
Модуль хранения заметок в JSON-файле.
"""

import json
import os
from datetime import datetime
from config import STORAGE_FILE


def _load() -> list:
    """Загружает заметки. Если файла нет — отдаёт пустой список."""
    if not os.path.exists(STORAGE_FILE):
        return []
    with open(STORAGE_FILE, encoding="utf-8") as f:
        try:
            return json.load(f).get("notes", [])
        except json.JSONDecodeError:
            return []


def _save(notes: list) -> None:
    """Сохраняет заметки в файл."""
    with open(STORAGE_FILE, "w", encoding="utf-8") as f:
        json.dump({"notes": notes}, f, ensure_ascii=False, indent=2)


def fetch_all() -> list:
    return _load()


def fetch_by_id(note_id: int) -> dict | None:
    return next((n for n in _load() if n["id"] == note_id), None)


def insert(title: str, text: str) -> dict:
    notes = _load()
    note = {
        "id": max((n["id"] for n in notes), default=0) + 1,
        "title": title.strip(),
        "text": text.strip(),
        "created_at": datetime.now().strftime("%d.%m.%Y %H:%M")
    }
    notes.append(note)
    _save(notes)
    return note


def delete(note_id: int) -> bool:
    notes = _load()
    filtered = [n for n in notes if n["id"] != note_id]
    if len(filtered) == len(notes):
        return False
    _save(filtered)
    return True


def patch_title(note_id: int, title: str) -> bool:
    notes = _load()
    for n in notes:
        if n["id"] == note_id:
            n["title"] = title.strip()
            _save(notes)
            return True
    return False


def patch_text(note_id: int, text: str) -> bool:
    notes = _load()
    for n in notes:
        if n["id"] == note_id:
            n["text"] = text.strip()
            _save(notes)
            return True
    return False
