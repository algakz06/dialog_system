from dataclasses import dataclass, field
from typing import Any

from .ontology import REQUIRED_SLOTS, SLOT_TO_ASK_ACTION

# Терминальное действие для каждого задачного интента (когда все слоты заполнены).
TERMINAL_ACTION: dict[str, str] = {
    "book_appointment": "confirm_booking",
    "cancel_appointment": "cancel_booking",
    "reschedule_appointment": "confirm_reschedule",
    "ask_doctor_schedule": "provide_schedule",
}

# Статусы диалога.
STATUS_IN_PROGRESS = "in_progress"
STATUS_COMPLETED = "completed"
STATUS_FAILED = "failed"

# Сколько подряд fallback-ов допускается, прежде чем диалог помечается failed.
MAX_FALLBACKS = 3


@dataclass
class DialogState:
    intent: str | None = None
    slots: dict[str, Any] = field(default_factory=dict)
    status: str = STATUS_IN_PROGRESS
    fallback_count: int = 0
    history: list[dict[str, Any]] = field(default_factory=list)

    def to_dict(self) -> dict[str, Any]:
        return {
            "intent": self.intent,
            "slots": dict(self.slots),
            "status": self.status,
            "fallback_count": self.fallback_count,
            "history": list(self.history),
        }


class DialogueManager:
    """Хранит состояние и выбирает действие на каждом шаге диалога."""

    def __init__(self, state: DialogState | None = None):
        self.state = state or DialogState()
        self._last_extracted = 0

    # --- State tracking ------------------------------------------------------
    def _update_state(self, nlu_result: dict[str, Any]) -> None:
        intent = nlu_result.get("intent", "fallback")
        slots = nlu_result.get("slots", {})

        if intent in TERMINAL_ACTION:
            # Смена задачного интента сбрасывает накопленные слоты,
            # чтобы не смешивать фреймы разных задач.
            if self.state.intent != intent:
                self.state.intent = intent
                self.state.slots = {}
            self.state.status = STATUS_IN_PROGRESS
        elif intent == "greeting" and self.state.intent is None:
            self.state.intent = "greeting"

        # Аккумулируем/перезаписываем слоты (поддержка исправлений).
        extracted = 0
        for key, value in slots.items():
            if value is not None and value != "":
                self.state.slots[key] = value
                extracted += 1
        self._last_extracted = extracted

        # Учёт «застреваний»: fallback без новых слотов считается провалом шага;
        # любой осмысленный шаг (распознан интент или извлечён слот) сбрасывает счётчик.
        if intent == "fallback" and extracted == 0:
            self.state.fallback_count += 1
        elif intent != "greeting":
            self.state.fallback_count = 0

    def _missing_slot(self, intent: str) -> str | None:
        for slot in REQUIRED_SLOTS.get(intent, ()):
            if not self.state.slots.get(slot):
                return slot
        return None

    # --- Action selection ----------------------------------------------------
    def _select_action(self, intent: str) -> str:
        if intent == "goodbye":
            self.state.status = STATUS_COMPLETED
            return "goodbye"

        # Активный задачный фрейм: из состояния либо из текущего интента.
        active = self.state.intent if self.state.intent in TERMINAL_ACTION else (
            intent if intent in TERMINAL_ACTION else None)

        # Нет активной задачи: приветствие либо fallback.
        if active is None:
            if intent == "greeting":
                return "greet"
            if self.state.fallback_count >= MAX_FALLBACKS:
                self.state.status = STATUS_FAILED
            return "fallback"

        # Есть активная задача, но шаг бессмысленный (fallback без новых слотов) —
        # сообщаем о непонимании, не теряя накопленное состояние.
        if intent == "fallback" and self._last_extracted == 0:
            if self.state.fallback_count >= MAX_FALLBACKS:
                self.state.status = STATUS_FAILED
            return "fallback"

        # Слот-филлинг: запрашиваем первый недостающий обязательный слот.
        missing = self._missing_slot(active)
        if missing is not None:
            return SLOT_TO_ASK_ACTION[missing]

        # Все слоты заполнены — терминальное действие (stub) и завершение задачи.
        self.state.status = STATUS_COMPLETED
        return TERMINAL_ACTION[active]

    # --- Публичный шаг -------------------------------------------------------
    def step(self, nlu_result: dict[str, Any]) -> dict[str, Any]:
        """Принимает результат NLU, возвращает {"action", "state"}."""
        self._update_state(nlu_result)
        intent = nlu_result.get("intent", "fallback")
        action = self._select_action(intent)

        self.state.history.append({
            "intent": intent,
            "slots": dict(nlu_result.get("slots", {})),
            "action": action,
        })
        return {"action": action, "state": self.state.to_dict()}
