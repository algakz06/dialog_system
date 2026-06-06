import datetime as dt
import re
from typing import Any

# --- Нормализация ------------------------------------------------------------

def normalize(text: str) -> str:
    text = text.lower().replace("ё", "е")
    return re.sub(r"\s+", " ", text).strip()


# --- Распознавание интента ---------------------------------------------------
# Триггеры упорядочены по приоритету проверки; book/cancel/reschedule имеют
# характерные глаголы, расписание — отдельные слова.
INTENT_TRIGGERS: dict[str, list[str]] = {
    "greeting": ["привет", "здравств", "добрый день", "доброе утро",
                 "добрый вечер", "здрав", "доброго дня"],
    "goodbye": ["до свидания", "пока", "спасибо, до", "всего доброго",
                "до встречи", "прощай", "заверш", "это все", "это всё"],
    "cancel_appointment": ["отмен", "удали запис", "удалить запис",
                           "убери запис", "снять запис", "сними запис"],
    "reschedule_appointment": ["перенес", "перенест", "перенос", "перенеси",
                               "измени дат", "изменить дат", "поменя",
                               "на другое время", "на другую дат", "сдвин"],
    "ask_doctor_schedule": ["расписани", "график работы", "когда принимает",
                            "во сколько принимает", "часы приема",
                            "когда работает", "график приема"],
    "book_appointment": ["запиш", "записа", "записать", "хочу на прием",
                         "хочу на приём", "на прием", "на приём", "запись к",
                         "попаст", "хочу к врачу", "хочу записат", "талон"],
}

# Порядок разрешения конфликтов, если по числу совпадений — ничья.
INTENT_PRIORITY = [
    "cancel_appointment",
    "reschedule_appointment",
    "ask_doctor_schedule",
    "book_appointment",
    "goodbye",
    "greeting",
]


def detect_intent(text: str) -> str:
    scores: dict[str, int] = {}
    for intent, triggers in INTENT_TRIGGERS.items():
        hits = sum(1 for t in triggers if t in text)
        if hits:
            scores[intent] = hits
    if not scores:
        return "fallback"
    best = max(scores.values())
    candidates = [i for i, s in scores.items() if s == best]
    if len(candidates) == 1:
        return candidates[0]
    for intent in INTENT_PRIORITY:
        if intent in candidates:
            return intent
    return candidates[0]


# --- Извлечение слотов -------------------------------------------------------

DOCTOR_SPECIALITIES = {
    "терапевт": "терапевт", "терапевту": "терапевт", "терапевта": "терапевт",
    "хирург": "хирург", "хирургу": "хирург", "хирурга": "хирург",
    "кардиолог": "кардиолог", "кардиологу": "кардиолог", "кардиолога": "кардиолог",
    "невролог": "невролог", "неврологу": "невролог", "невролога": "невролог",
    "окулист": "окулист", "окулисту": "окулист",
    "офтальмолог": "офтальмолог", "офтальмологу": "офтальмолог",
    "лор": "лор", "лору": "лор",
    "стоматолог": "стоматолог", "стоматологу": "стоматолог", "стоматолога": "стоматолог",
    "дерматолог": "дерматолог", "дерматологу": "дерматолог",
    "педиатр": "педиатр", "педиатру": "педиатр", "педиатра": "педиатр",
    "гинеколог": "гинеколог", "гинекологу": "гинеколог",
    "уролог": "уролог", "урологу": "уролог",
    "эндокринолог": "эндокринолог", "эндокринологу": "эндокринолог",
    "ортопед": "ортопед", "ортопеду": "ортопед",
    "лаур": "лор",  # частая опечатка
}

MONTHS = {
    "январ": 1, "феврал": 2, "март": 3, "апрел": 4, "ма": 5, "июн": 6,
    "июл": 7, "август": 8, "сентябр": 9, "октябр": 10, "ноябр": 11, "декабр": 12,
}

WEEKDAYS = {
    "понедельник": 0, "вторник": 1, "сред": 2, "четверг": 3,
    "пятниц": 4, "суббот": 5, "воскресень": 6,
}


def _today(context: dict[str, Any] | None) -> dt.date:
    if context and context.get("today"):
        val = context["today"]
        if isinstance(val, dt.date):
            return val
        return dt.date.fromisoformat(str(val))
    return dt.date.today()


def extract_doctor(text: str) -> str | None:
    for token, canonical in DOCTOR_SPECIALITIES.items():
        if re.search(rf"\b{re.escape(token)}\b", text):
            return canonical
    return None


def extract_date(text: str, today: dt.date) -> str | None:
    # Относительные даты.
    if "послезавтра" in text:
        return (today + dt.timedelta(days=2)).isoformat()
    if "завтра" in text:
        return (today + dt.timedelta(days=1)).isoformat()
    if "сегодня" in text:
        return today.isoformat()

    # ISO: 2025-03-20
    m = re.search(r"\b(\d{4})-(\d{2})-(\d{2})\b", text)
    if m:
        try:
            return dt.date(int(m[1]), int(m[2]), int(m[3])).isoformat()
        except ValueError:
            pass

    # DD.MM(.YYYY) или DD/MM
    m = re.search(r"\b(\d{1,2})[./](\d{1,2})(?:[./](\d{2,4}))?\b", text)
    if m:
        day, month = int(m[1]), int(m[2])
        year = today.year
        if m[3]:
            year = int(m[3])
            if year < 100:
                year += 2000
        try:
            return dt.date(year, month, day).isoformat()
        except ValueError:
            pass

    # "5 марта" / "5 марта 2025"
    m = re.search(r"\b(\d{1,2})\s+([а-я]+)(?:\s+(\d{4}))?", text)
    if m:
        day = int(m[1])
        word = m[2]
        for stem, month in MONTHS.items():
            if word.startswith(stem):
                year = int(m[3]) if m[3] else today.year
                try:
                    return dt.date(year, month, day).isoformat()
                except ValueError:
                    pass
                break

    # День недели -> ближайший такой день в будущем.
    for stem, wd in WEEKDAYS.items():
        if stem in text:
            delta = (wd - today.weekday()) % 7
            delta = delta or 7
            return (today + dt.timedelta(days=delta)).isoformat()
    return None


def extract_time(text: str) -> str | None:
    # HH:MM
    m = re.search(r"\b([01]?\d|2[0-3]):([0-5]\d)\b", text)
    if m:
        return f"{int(m[1]):02d}:{m[2]}"
    # "в 15 часов", "на 9 утра" — час задаётся словесным маркером времени.
    m = re.search(r"\b(?:в|на|к)\s+(\d{1,2})\s*(?:час\w*|ч\b|утра|вечера|дня)", text)
    if not m:
        # Голое "в 10" (не часть даты вроде "в 10.03" и не "в 10:00").
        m = re.search(r"\bв\s+(\d{1,2})\b(?![\s.:]*\d)(?!\s*[а-я])", text)
    if m:
        hour = int(m[1])
        if 0 <= hour <= 23:
            if "вечер" in text and hour < 12:
                hour += 12
            return f"{hour:02d}:00"
    return None


def extract_patient_name(text: str) -> str | None:
    # "меня зовут Иван", "на имя Иван Петров", "пациент Иван Петров", "это Иван"
    patterns = [
        r"меня зовут\s+([а-яё]+(?:\s+[а-яё]+){0,2})",
        r"на имя\s+([а-яё]+(?:\s+[а-яё]+){0,2})",
        r"пациент[а]?\s+([а-яё]+(?:\s+[а-яё]+){0,2})",
        r"\bя\s+([а-яё]+(?:\s+[а-яё]+)?)\s*$",
    ]
    for pat in patterns:
        m = re.search(pat, text)
        if m:
            return " ".join(w.capitalize() for w in m[1].split())
    return None


def extract_time_loose(text: str) -> str | None:
    t = extract_time(text)
    if t:
        return t
    # HH-MM / HH.MM / HH MM (например, "12-00", "12 00")
    m = re.search(r"\b([01]?\d|2[0-3])[-.\s]([0-5]\d)\b", text)
    if m:
        return f"{int(m[1]):02d}:{m[2]}"
    # Сплошное HHMM ("1200")
    m = re.fullmatch(r"\s*([01]?\d|2[0-3])([0-5]\d)\s*", text)
    if m:
        return f"{int(m[1]):02d}:{m[2]}"
    # Голый час ("12")
    m = re.fullmatch(r"\s*([01]?\d|2[0-3])\s*", text)
    if m:
        return f"{int(m[1]):02d}:00"
    return None


def extract_name_loose(text: str) -> str | None:
    s = text.strip(" .,!?")
    if not s or any(ch.isdigit() for ch in s):
        return None
    # 1–3 слова из букв (кириллица или латиница), без служебных символов.
    if re.fullmatch(r"[a-zа-яё][a-zа-яё-]*(?:\s+[a-zа-яё][a-zа-яё-]*){0,2}", s):
        return " ".join(w.capitalize() for w in s.split())
    return None


def resolve_requested_slot(slot: str, text: str, today: dt.date) -> str | None:
    """Извлечь значение явно запрошенного DM слота из ответной реплики."""
    if slot == "date":
        return extract_date(text, today)
    if slot == "time":
        return extract_time_loose(text)
    if slot == "patient_name":
        return extract_name_loose(text)
    if slot == "doctor":
        return extract_doctor(text) or extract_name_loose(text)
    return None


# Короткие формы («боль», «боли») закреплены границей слова \b с обеих
# сторон, чтобы не срабатывать внутри «большое», «больница» и т.п.
SYMPTOM_PATTERNS = [r"болит[а-яё ]*", r"болят[а-яё ]*", r"боль\b", r"боли\b",
                    r"температур\w*", r"кашел\w*", r"насморк", r"тошнит",
                    r"головокружен\w*", r"жалоб\w*", r"плохо себя[а-яё ]*"]


def extract_symptom(text: str) -> str | None:
    for pat in SYMPTOM_PATTERNS:
        m = re.search(rf"\b({pat})", text)
        if m:
            return m[1].strip()
    return None


# Задачные интенты — те, что ведут слот-филлинг.
TASK_INTENTS = {"book_appointment", "cancel_appointment",
                "reschedule_appointment", "ask_doctor_schedule"}


def nlu(user_text: str, context: dict[str, Any] | None = None) -> dict[str, Any]:
    """Главная функция NLU (контекстно-зависимая).

    Возвращает структуру вида ``{"intent": str, "slots": {...}}``.

    ``context`` опционален и может содержать:
      * ``today``         — дата-якорь для относительных дат (воспроизводимость);
      * ``expected_slot`` — слот, который DM запросил на прошлом шаге; ответ-реплика
        трактуется как значение этого слота (механизм requested slot);
      * ``active_intent`` — текущий задачный интент диалога; реплика-ответ без
        собственного интент-слова наследует его (а не помечается fallback).
    """
    norm = normalize(user_text)
    today = _today(context)
    expected_slot = (context or {}).get("expected_slot")
    active_intent = (context or {}).get("active_intent")
    intent = detect_intent(norm)

    slots: dict[str, Any] = {}
    doctor = extract_doctor(norm)
    if doctor:
        slots["doctor"] = doctor
    date = extract_date(norm, today)
    if date:
        slots["date"] = date
    time = extract_time(norm)
    if time:
        slots["time"] = time
    name = extract_patient_name(norm)
    if name:
        slots["patient_name"] = name
    symptom = extract_symptom(norm)
    if symptom:
        slots["symptom"] = symptom

    # Контекст: если DM запросил слот, а текст не несёт собственного интента,
    # пробуем разобрать ответ как значение запрошенного слота (форматы вроде
    # "12-00", голое имя "Даниил" и т.п.).
    if intent == "fallback" and expected_slot and expected_slot not in slots:
        value = resolve_requested_slot(expected_slot, norm, today)
        if value:
            slots[expected_slot] = value

    # Реплика-ответ наследует активный задачный интент (контекстный интент).
    if intent == "fallback" and slots and active_intent in TASK_INTENTS:
        intent = active_intent

    return {"intent": intent, "slots": slots}
