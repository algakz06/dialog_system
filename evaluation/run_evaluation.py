import json
import sys
from pathlib import Path

import pandas as pd

for _stream in (sys.stdout, sys.stderr):
    _reconfigure = getattr(_stream, "reconfigure", None)
    if _reconfigure is not None:
        try:
            _reconfigure(encoding="utf-8", errors="replace")
        except (ValueError, OSError):
            pass

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "src"))
sys.path.insert(0, str(ROOT / "data"))

from dialog_system import DialogSystem  # noqa: E402
from test_dialogs import DIALOGS, REFERENCE_DATE  # noqa: E402

COLUMNS = [
    "dialog_id", "step", "user_text", "bot_text",
    "expected_intent", "expected_slots", "expected_action",
    "predicted_intent", "predicted_slots", "actual_action", "status",
]


def build_dataframe() -> pd.DataFrame:
    context = {"today": REFERENCE_DATE}
    rows: list[dict] = []
    for dialog_id, turns in DIALOGS.items():
        system = DialogSystem()
        for step, (user_text, exp_intent, exp_slots, exp_action) in enumerate(turns, start=1):
            out = system.respond(user_text, context)
            rows.append({
                "dialog_id": dialog_id,
                "step": step,
                "user_text": user_text,
                "bot_text": out["bot_text"],
                "expected_intent": exp_intent,
                "expected_slots": exp_slots,
                "expected_action": exp_action,
                "predicted_intent": out["predicted_intent"],
                "predicted_slots": out["predicted_slots"],
                "actual_action": out["actual_action"],
                "status": out["status"],
            })
    return pd.DataFrame(rows, columns=COLUMNS)


def main() -> None:
    from metrics import compute_all  # noqa: E402

    df = build_dataframe()

    out_csv = ROOT / "evaluation" / "results.csv"
    df.to_csv(out_csv, index=False)

    pd.set_option("display.max_colwidth", 40)
    pd.set_option("display.width", 200)

    print("=" * 100)
    print("ТАБЛИЦА ДИАЛОГОВ (DataFrame)")
    print("=" * 100)
    print(df[["dialog_id", "step", "user_text", "predicted_intent",
              "actual_action", "expected_action", "status"]].to_string(index=False))
    print(f"\nПолная таблица сохранена в: {out_csv}")

    metrics = compute_all(df)
    print("\n" + "=" * 100)
    print("МЕТРИКИ КАЧЕСТВА")
    print("=" * 100)
    print(json.dumps(metrics, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
