from typing import Any

from .dm import TERMINAL_ACTION, DialogueManager, DialogState
from .nlg import nlg
from .nlu import nlu
from .ontology import SLOT_TO_ASK_ACTION

# ask_<slot> -> имя слота, который DM запросил этим действием.
ASK_ACTION_TO_SLOT = {action: slot for slot, action in SLOT_TO_ASK_ACTION.items()}


class DialogSystem:
    def __init__(self):
        self.dm = DialogueManager()
        self._expected_slot: str | None = None

    def reset(self) -> None:
        self.dm = DialogueManager(DialogState())
        self._expected_slot = None

    def respond(self, user_text: str, context: dict[str, Any] | None = None) -> dict[str, Any]:
        """Один шаг диалога.

        Возвращает словарь с результатами всех трёх компонентов, удобный
        для заполнения строки DataFrame на этапе оценки.
        """
        ctx = dict(context or {})
        ctx.setdefault("expected_slot", self._expected_slot)
        active = self.dm.state.intent
        ctx.setdefault("active_intent", active if active in TERMINAL_ACTION else None)

        nlu_result = nlu(user_text, ctx)
        dm_result = self.dm.step(nlu_result)
        action = dm_result["action"]
        state = dm_result["state"]
        response = nlg(action, state)

        # Запоминаем, какой слот DM запросил, — пригодится на следующем шаге.
        self._expected_slot = ASK_ACTION_TO_SLOT.get(action)

        return {
            "user_text": user_text,
            "predicted_intent": nlu_result["intent"],
            "predicted_slots": nlu_result["slots"],
            "actual_action": action,
            "status": state["status"],
            "bot_text": response,
            "state": state,
        }
