import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "src"))

from dialog_system import DialogSystem, DialogueManager, nlg, nlu

CTX = {"today": "2025-03-15"}


def test_nlu_intent_and_slots():
    r = nlu("Хочу записаться к кардиологу на 20 марта в 15:00", CTX)
    assert r["intent"] == "book_appointment"
    assert r["slots"]["doctor"] == "кардиолог"
    assert r["slots"]["date"] == "2025-03-20"
    assert r["slots"]["time"] == "15:00"


def test_nlu_relative_date():
    assert nlu("на завтра", CTX)["slots"]["date"] == "2025-03-16"


def test_nlu_symptom_not_in_bolshoe():
    # «большое» не должно распознаваться как симптом «боль».
    assert "symptom" not in nlu("спасибо большое", CTX)["slots"]


def test_dm_slot_filling_order():
    dm = DialogueManager()
    out = dm.step({"intent": "book_appointment", "slots": {"doctor": "лор"}})
    assert out["action"] == "ask_date"


def test_dm_completes_when_slots_filled():
    dm = DialogueManager()
    dm.step({"intent": "book_appointment",
             "slots": {"doctor": "лор", "date": "2025-03-20",
                       "time": "10:00", "patient_name": "Иван"}})
    assert dm.state.status == "completed"


def test_dm_correction_overwrites_slot():
    dm = DialogueManager()
    dm.step({"intent": "book_appointment", "slots": {"doctor": "кардиолог"}})
    dm.step({"intent": "fallback", "slots": {"doctor": "невролог"}})
    assert dm.state.slots["doctor"] == "невролог"


def test_nlg_inserts_slots():
    state = {"slots": {"doctor": "лор", "date": "2025-03-20",
                       "time": "10:00", "patient_name": "Иван"}, "history": []}
    text = nlg("confirm_booking", state)
    assert "лор" in text and "2025-03-20" in text and "Иван" in text


def test_end_to_end_booking():
    s = DialogSystem()
    s.respond("Здравствуйте", CTX)
    s.respond("Запишите к терапевту", CTX)
    s.respond("на 20 марта", CTX)
    s.respond("в 10:00", CTX)
    out = s.respond("Меня зовут Анна", CTX)
    assert out["actual_action"] == "confirm_booking"
    assert out["status"] == "completed"


def _run_all():
    fns = [v for k, v in sorted(globals().items()) if k.startswith("test_")]
    for fn in fns:
        fn()
        print(f"OK  {fn.__name__}")
    print(f"\n{len(fns)} тестов пройдено.")


if __name__ == "__main__":
    _run_all()
