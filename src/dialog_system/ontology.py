from dataclasses import dataclass, field


@dataclass(frozen=True)
class IntentSpec:
    name: str
    description: str
    # Слоты, без которых интент не может быть выполнен (frame slots).
    required_slots: tuple[str, ...] = field(default_factory=tuple)


@dataclass(frozen=True)
class SlotSpec:
    name: str
    dtype: str
    description: str


@dataclass(frozen=True)
class ActionSpec:
    name: str
    description: str


# --- Интенты -----------------------------------------------------------------
INTENTS: dict[str, IntentSpec] = {
    "book_appointment": IntentSpec(
        "book_appointment",
        "Пользователь хочет записаться на приём",
        required_slots=("doctor", "date", "time", "patient_name"),
    ),
    "cancel_appointment": IntentSpec(
        "cancel_appointment",
        "Пользователь хочет отменить существующую запись",
        required_slots=("doctor", "date"),
    ),
    "reschedule_appointment": IntentSpec(
        "reschedule_appointment",
        "Пользователь хочет изменить дату или время записи",
        required_slots=("doctor", "date", "time"),
    ),
    "ask_doctor_schedule": IntentSpec(
        "ask_doctor_schedule",
        "Пользователь хочет узнать расписание врача",
        required_slots=("doctor",),
    ),
    "greeting": IntentSpec("greeting", "Пользователь здоровается"),
    "goodbye": IntentSpec("goodbye", "Пользователь завершает диалог"),
    "fallback": IntentSpec("fallback", "Система не смогла понять запрос пользователя"),
}


# --- Слоты --------------------------------------------------------------------
SLOTS: dict[str, SlotSpec] = {
    "doctor": SlotSpec("doctor", "строка", "Имя или специализация врача"),
    "date": SlotSpec("date", "дата", "День записи в формате YYYY-MM-DD"),
    "time": SlotSpec("time", "время", "Время записи в формате HH:MM"),
    "patient_name": SlotSpec("patient_name", "строка", "Имя пациента"),
    "symptom": SlotSpec("symptom", "строка", "Жалоба или причина обращения"),
}


# --- Действия -----------------------------------------------------------------
ACTIONS: dict[str, ActionSpec] = {
    "greet": ActionSpec("greet", "Поприветствовать пользователя"),
    "ask_doctor": ActionSpec("ask_doctor", "Запросить имя или специализацию врача"),
    "ask_date": ActionSpec("ask_date", "Запросить дату записи"),
    "ask_time": ActionSpec("ask_time", "Запросить время записи"),
    "ask_patient_name": ActionSpec("ask_patient_name", "Запросить имя пациента"),
    "confirm_booking": ActionSpec("confirm_booking", "Подтвердить успешную запись"),
    "cancel_booking": ActionSpec("cancel_booking", "Отменить запись"),
    "confirm_reschedule": ActionSpec("confirm_reschedule", "Подтвердить перенос записи"),
    "provide_schedule": ActionSpec("provide_schedule", "Предоставить расписание врача"),
    "fallback": ActionSpec("fallback", "Сообщить, что запрос не понят"),
    "goodbye": ActionSpec("goodbye", "Завершить диалог"),
}


# Слоты, которые требуются для каждого интента (используется DM при slot-filling).
# Порядок важен: DM запрашивает недостающие слоты именно в этом порядке.
REQUIRED_SLOTS: dict[str, tuple[str, ...]] = {
    name: spec.required_slots for name, spec in INTENTS.items()
}

# Какое действие запрашивает какой слот (action selection для незаполненных слотов).
SLOT_TO_ASK_ACTION: dict[str, str] = {
    "doctor": "ask_doctor",
    "date": "ask_date",
    "time": "ask_time",
    "patient_name": "ask_patient_name",
}
