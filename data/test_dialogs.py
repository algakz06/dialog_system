REFERENCE_DATE = "2025-03-15"  # суббота

# Каждый turn: (user_text, expected_intent, expected_slots, expected_action)
DIALOGS: dict[str, list[tuple[str, str, dict, str]]] = {
    # === Обычные сценарии =====================================================
    "d01_book_basic": [
        ("Здравствуйте!", "greeting", {}, "greet"),
        ("Хочу записаться к кардиологу", "book_appointment", {"doctor": "кардиолог"}, "ask_date"),
        ("Запишите на 20 марта", "book_appointment", {"date": "2025-03-20"}, "ask_time"),
        ("в 15:00", "book_appointment", {"time": "15:00"}, "ask_patient_name"),
        ("Меня зовут Иван Петров", "book_appointment", {"patient_name": "Иван Петров"}, "confirm_booking"),
    ],
    "d02_schedule_then_book": [
        ("Добрый день", "greeting", {}, "greet"),
        ("Подскажите расписание невролога", "ask_doctor_schedule", {"doctor": "невролог"}, "provide_schedule"),
        ("Тогда запишите меня к неврологу", "book_appointment", {"doctor": "невролог"}, "ask_date"),
        ("на 2025-03-25", "book_appointment", {"date": "2025-03-25"}, "ask_time"),
        ("на 11:30", "book_appointment", {"time": "11:30"}, "ask_patient_name"),
        ("Пациент Анна Смирнова", "book_appointment", {"patient_name": "Анна Смирнова"}, "confirm_booking"),
    ],
    "d03_cancel_basic": [
        ("Привет", "greeting", {}, "greet"),
        ("Мне нужно отменить приём", "cancel_appointment", {}, "ask_doctor"),
        ("у стоматолога", "cancel_appointment", {"doctor": "стоматолог"}, "ask_date"),
        ("запись была на 18 марта", "cancel_appointment", {"date": "2025-03-18"}, "cancel_booking"),
        ("Спасибо, до свидания", "goodbye", {}, "goodbye"),
    ],
    "d04_reschedule_basic": [
        ("Добрый день!", "greeting", {}, "greet"),
        ("Нужно перенести запись к терапевту", "reschedule_appointment", {"doctor": "терапевт"}, "ask_date"),
        ("на завтра", "reschedule_appointment", {"date": "2025-03-16"}, "ask_time"),
        ("в 9 утра", "reschedule_appointment", {"time": "09:00"}, "confirm_reschedule"),
        ("Спасибо большое, до свидания", "goodbye", {}, "goodbye"),
    ],
    # === Сложные сценарии =====================================================
    "d05_slot_correction": [  # смена решения / исправление слотов
        ("Здравствуйте", "greeting", {}, "greet"),
        ("Запишите к кардиологу на 20 марта в 10:00", "book_appointment",
         {"doctor": "кардиолог", "date": "2025-03-20", "time": "10:00"}, "ask_patient_name"),
        ("Ой, нет, лучше к неврологу", "book_appointment", {"doctor": "невролог"}, "ask_patient_name"),
        ("пусть будет 22 марта", "book_appointment", {"date": "2025-03-22"}, "ask_patient_name"),
        ("Меня зовут Олег", "book_appointment", {"patient_name": "Олег"}, "confirm_booking"),
    ],
    "d06_typos_bare_name": [  # опечатки + голое имя в ответ на запрос слота
        ("Здравствйте", "greeting", {}, "greet"),
        ("хочу записаца к лору", "book_appointment", {"doctor": "лор"}, "ask_date"),
        ("на 19.03", "book_appointment", {"date": "2025-03-19"}, "ask_time"),
        ("в 14:00", "book_appointment", {"time": "14:00"}, "ask_patient_name"),
        ("Иван", "book_appointment", {"patient_name": "Иван"}, "confirm_booking"),
    ],
    "d07_ambiguous_then_recover": [  # неоднозначное начало -> fallback -> восстановление
        ("Здравствуйте", "greeting", {}, "greet"),
        ("Мне бы это самое... ну вы поняли", "fallback", {}, "fallback"),
        ("врача хочу", "fallback", {}, "fallback"),
        ("запишите к окулисту", "book_appointment", {"doctor": "окулист"}, "ask_date"),
        ("на 21 марта в 12:00", "book_appointment", {"date": "2025-03-21", "time": "12:00"}, "ask_patient_name"),
        ("На имя Петрова Мария", "book_appointment", {"patient_name": "Петрова Мария"}, "confirm_booking"),
    ],
    "d08_out_of_order": [  # слоты предоставлены не по порядку
        ("Добрый вечер", "greeting", {}, "greet"),
        ("Запишите меня на 25 марта в 16:30", "book_appointment",
         {"date": "2025-03-25", "time": "16:30"}, "ask_doctor"),
        ("к дерматологу", "book_appointment", {"doctor": "дерматолог"}, "ask_patient_name"),
        ("пациент Сергей Иванов", "book_appointment", {"patient_name": "Сергей Иванов"}, "confirm_booking"),
        ("До свидания", "goodbye", {}, "goodbye"),
    ],
    "d09_ambiguous_date": [  # неоднозначная относительная дата
        ("Привет", "greeting", {}, "greet"),
        ("хочу перенести приём к гинекологу", "reschedule_appointment", {"doctor": "гинеколог"}, "ask_date"),
        ("на следующий вторник", "reschedule_appointment", {"date": "2025-03-25"}, "ask_time"),
        ("в 13:00", "reschedule_appointment", {"time": "13:00"}, "confirm_reschedule"),
        ("спасибо, до свидания", "goodbye", {}, "goodbye"),
    ],
    "d10_unrecognized_fail": [  # система не понимает -> диалог проваливается
        ("эй", "fallback", {}, "fallback"),
        ("asdfgh", "fallback", {}, "fallback"),
        ("что ты умеешь?", "fallback", {}, "fallback"),
        ("ладно", "fallback", {}, "fallback"),
        ("забей", "fallback", {}, "fallback"),
    ],
}
