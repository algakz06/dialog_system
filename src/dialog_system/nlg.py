from typing import Any

# Несколько вариантов на действие повышают diversity ответов.
TEMPLATES: dict[str, list[str]] = {
    "greet": [
        "Здравствуйте! Я помогу записаться к врачу, отменить или перенести запись. Что вы хотите сделать?",
        "Добрый день! Чем могу помочь: запись, отмена или перенос приёма?",
    ],
    "confirm_booking": [
        "Готово! Записал(а) {patient_name} к врачу «{doctor}» на {date} в {time}.",
        "Запись подтверждена: {patient_name}, врач «{doctor}», {date}, {time}.",
    ],
    "cancel_booking": [
        "Запись к врачу «{doctor}» на {date} отменена.",
        "Готово, отменил(а) запись к «{doctor}» на {date}.",
    ],
    "confirm_reschedule": [
        "Перенёс(ла) запись к врачу «{doctor}» на {date} в {time}.",
        "Готово! Новая дата приёма у «{doctor}» — {date}, {time}.",
    ],
    "provide_schedule": [
        "Врач «{doctor}» принимает в будни с 09:00 до 18:00.",
        "Расписание врача «{doctor}»: понедельник–пятница, 09:00–18:00.",
    ],
    "fallback": [
        "Извините, я вас не понял(а). Я могу записать, отменить или перенести приём, либо подсказать расписание врача.",
        "Не удалось распознать запрос. Уточните, пожалуйста, что вы хотите сделать?",
    ],
    "goodbye": [
        "Будьте здоровы! До свидания.",
        "Спасибо за обращение, всего доброго!",
    ],
}


# Вопросы о слотах формулируются по-разному в зависимости от интента:
# «записать» для записи, «отменить» для отмены, «перенести» для переноса и т.д.
# Ключ "_default" используется, если интент не задан/неизвестен.
ASK_TEMPLATES: dict[str, dict[str, list[str]]] = {
    "ask_doctor": {
        "book_appointment": ["К какому врачу или специалисту вас записать?"],
        "cancel_appointment": ["Запись к какому врачу нужно отменить?"],
        "reschedule_appointment": ["Запись к какому врачу нужно перенести?"],
        "ask_doctor_schedule": ["Расписание какого врача вас интересует?"],
        "_default": ["Подскажите, пожалуйста, специализацию или имя врача."],
    },
    "ask_date": {
        "book_appointment": ["На какую дату вы хотите записаться?",
                             "Уточните, пожалуйста, желаемую дату приёма."],
        "cancel_appointment": ["На какую дату оформлена запись, которую нужно отменить?"],
        "reschedule_appointment": ["На какую дату перенести запись?"],
        "_default": ["Уточните, пожалуйста, дату."],
    },
    "ask_time": {
        "book_appointment": ["На какое время вам удобно?",
                             "Во сколько вам удобно прийти на приём?"],
        "reschedule_appointment": ["На какое время перенести запись?"],
        "_default": ["Уточните, пожалуйста, время."],
    },
    "ask_patient_name": {
        "book_appointment": ["На чьё имя оформить запись?",
                             "Назовите, пожалуйста, имя пациента."],
        "_default": ["Назовите, пожалуйста, имя пациента."],
    },
}


def _pick(variants: list[str], state: dict[str, Any]) -> str:
    # Детерминированный выбор варианта на основе содержимого состояния.
    seed = len(str(sorted(state.get("slots", {}).items()))) + len(state.get("history", []))
    return variants[seed % len(variants)]


def nlg(action: str, state: dict[str, Any]) -> str:
    """Главная функция NLG: по действию и состоянию возвращает текст ответа."""
    if action in ASK_TEMPLATES:
        by_intent = ASK_TEMPLATES[action]
        variants = by_intent.get(state.get("intent"), by_intent["_default"])
    else:
        variants = TEMPLATES.get(action)
    if not variants:
        return TEMPLATES["fallback"][0]

    slots = state.get("slots", {})
    template = _pick(variants, state)
    try:
        return template.format(**{k: slots.get(k, "—") for k in
                                  ("doctor", "date", "time", "patient_name", "symptom")})
    except (KeyError, IndexError):
        return template
