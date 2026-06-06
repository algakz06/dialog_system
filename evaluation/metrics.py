from typing import Any

import pandas as pd

TERMINAL_ACTIONS = {"confirm_booking", "cancel_booking", "confirm_reschedule", "provide_schedule"}


# === 4.3 NLU =================================================================

def intent_accuracy(df: pd.DataFrame) -> float:
    """Доля реплик с верно определённым интентом."""
    correct = (df["expected_intent"] == df["predicted_intent"]).sum()
    return correct / len(df) if len(df) else 0.0


def slot_f1(df: pd.DataFrame) -> dict[str, float]:
    """Micro-average Precision/Recall/F1 по слотам.

    TP/FP/FN суммируются по всем репликам, затем считаются метрики.
    Слот считается верным только при совпадении и ключа, и значения.
    """
    tp = fp = fn = 0
    for _, row in df.iterrows():
        exp: dict[str, Any] = row["expected_slots"] or {}
        pred: dict[str, Any] = row["predicted_slots"] or {}
        for k, v in pred.items():
            if exp.get(k) == v:
                tp += 1
            else:
                fp += 1
        for k, v in exp.items():
            if pred.get(k) != v:
                fn += 1
    precision = tp / (tp + fp) if (tp + fp) else 0.0
    recall = tp / (tp + fn) if (tp + fn) else 0.0
    f1 = 2 * precision * recall / (precision + recall) if (precision + recall) else 0.0
    return {"precision": precision, "recall": recall, "f1": f1, "tp": tp, "fp": fp, "fn": fn}


# === 4.4 DM ==================================================================

def action_accuracy(df: pd.DataFrame) -> float:
    """Доля шагов с верно выбранным действием DM."""
    correct = (df["expected_action"] == df["actual_action"]).sum()
    return correct / len(df) if len(df) else 0.0


def task_success_rate(df: pd.DataFrame) -> float:
    """Доля диалогов, завершившихся со статусом completed (по последнему шагу)."""
    last = df.sort_values("step").groupby("dialog_id").tail(1)
    return (last["status"] == "completed").mean() if len(last) else 0.0


def turns_per_success(df: pd.DataFrame) -> float:
    """Среднее число реплик в успешно завершённых диалогах."""
    last = df.sort_values("step").groupby("dialog_id").tail(1)
    success_ids = last.loc[last["status"] == "completed", "dialog_id"]
    if success_ids.empty:
        return 0.0
    counts = df[df["dialog_id"].isin(success_ids)].groupby("dialog_id").size()
    return float(counts.mean())


# === 4.5 NLG =================================================================

def slot_correctness(df: pd.DataFrame) -> float:
    """Доля терминальных ответов, где все значения слотов вставлены корректно.

    Проверяется, что значения заполненных слотов из эталона данного шага
    присутствуют в тексте ответа bot_text.
    """
    rows = df[df["actual_action"].isin(TERMINAL_ACTIONS)]
    if rows.empty:
        return 0.0
    ok = 0
    for _, row in rows.iterrows():
        text = str(row["bot_text"])
        slots = row["predicted_slots"] or {}
        values = [str(v) for v in slots.values()]
        if all(v in text for v in values) and values:
            ok += 1
        elif not values:
            ok += 1  # действие без слотов (например, provide_schedule без значений)
    return ok / len(rows)


def diversity(df: pd.DataFrame) -> float:
    """Лексическое разнообразие ответов: доля уникальных текстов ответов."""
    texts = df["bot_text"].astype(str)
    return texts.nunique() / len(texts) if len(texts) else 0.0


# === Сводка ==================================================================

def compute_all(df: pd.DataFrame) -> dict[str, Any]:
    sf1 = slot_f1(df)
    return {
        "nlu": {
            "intent_accuracy": intent_accuracy(df),
            "slot_precision": sf1["precision"],
            "slot_recall": sf1["recall"],
            "slot_f1": sf1["f1"],
            "slot_counts": {"tp": sf1["tp"], "fp": sf1["fp"], "fn": sf1["fn"]},
        },
        "dm": {
            "action_accuracy": action_accuracy(df),
            "task_success_rate": task_success_rate(df),
            "turns_per_success": turns_per_success(df),
        },
        "nlg": {
            "slot_correctness": slot_correctness(df),
            "diversity": diversity(df),
        },
    }
