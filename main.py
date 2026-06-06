"""Интерактивный диалог с системой записи к врачу.

Запуск:
    python main.py

Введите сообщение и нажмите Enter. Для выхода: пустая строка, "выход" или Ctrl+C.
"""

from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent / "src"))

from dialog_system import DialogSystem


def _force_utf8_io() -> None:
    """Защита от UnicodeEncodeError в консолях с не-UTF-8 кодировкой.

    На русской Windows консоль по умолчанию использует cp866/cp1251, где нет,
    например, кавычек-«ёлочек». Без этого вывод подтверждения записи падал бы
    с ошибкой. Переключаем потоки на UTF-8 (с заменой непредставимых символов).
    """
    for stream in (sys.stdout, sys.stdin, sys.stderr):
        reconfigure = getattr(stream, "reconfigure", None)
        if reconfigure is not None:
            try:
                reconfigure(encoding="utf-8", errors="replace")
            except (ValueError, OSError):
                pass


_force_utf8_io()


def main() -> None:
    system = DialogSystem()
    print("Диалоговая система записи к врачу. Напишите сообщение (пустая строка — выход).\n")
    print("Бот:", "Здравствуйте! Я помогу записаться к врачу, отменить или перенести запись.")
    while True:
        try:
            user_text = input("Вы: ").strip()
        except (EOFError, KeyboardInterrupt):
            print("\nБот: До свидания!")
            break
        if not user_text or user_text.lower() in {"выход", "exit", "quit"}:
            print("Бот: До свидания!")
            break
        out = system.respond(user_text)
        print(f"Бот: {out['bot_text']}")
        print(f"     [intent={out['predicted_intent']} | action={out['actual_action']} "
              f"| slots={out['predicted_slots']} | status={out['status']}]")


if __name__ == "__main__":
    main()
