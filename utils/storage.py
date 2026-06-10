import json
from pathlib import Path

_FILE = Path("completed_events.json")


def _load() -> list:
    if _FILE.exists():
        return json.loads(_FILE.read_text())
    return []


def _save(data: list) -> None:
    _FILE.write_text(json.dumps(data, ensure_ascii=False, indent=2))


def mark_completed(uid: str, dtstart_iso: str) -> None:
    data = _load()
    key = f"{uid}|{dtstart_iso}"
    if key not in data:
        data.append(key)
    _save(data)


def load_completed() -> set:
    return set(_load())
