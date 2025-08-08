# logic/rahd_temporal.py
from typing import List, Dict, Any
from datetime import datetime
import json
import os
from zoneinfo import ZoneInfo


class TemporalMemory:
    """
    Egyszerű, JSON-fájlon alapuló időbeli eseménytár.
    - Időzóna: Europe/Budapest (alapértelmezett).
    - Minden esemény: { "timestamp": ISO 8601 (offsettel), "event_type": str, "data": dict }.
    - Komplexitás: O(n) a teljes eseménylistára nézve (betöltés/szűrés/mentés).
    """

    def __init__(self, storage_file: str = "temporal_memory.json"):
        self.storage_file = storage_file
        # Ha van mappa a megadott úthoz, hozzuk létre (Docker volume-okhoz is kényelmes).
        if os.path.dirname(storage_file):
            os.makedirs(os.path.dirname(storage_file), exist_ok=True)

    # ---- belső segédek ----
    def _load(self) -> List[Dict[str, Any]]:
        if not os.path.exists(self.storage_file):
            return []
        try:
            with open(self.storage_file, "r", encoding="utf-8") as f:
                data = json.load(f)
            return data if isinstance(data, list) else []
        except Exception:
            return []

    def _save(self, events: List[Dict[str, Any]]) -> None:
        with open(self.storage_file, "w", encoding="utf-8") as f:
            json.dump(events, f, ensure_ascii=False, indent=2)

    def _ensure_aware(self, dt: datetime) -> datetime:
        """Naiv datetime esetén Europe/Budapest időzónát adunk."""
        if dt.tzinfo is None or dt.tzinfo.utcoffset(dt) is None:
            return dt.replace(tzinfo=ZoneInfo("Europe/Budapest"))
        return dt

    # ---- publikus API ----
    def add_event(self, event_type: str, data: Dict):
        """
        Esemény mentése ISO 8601 időbélyeggel (Europe/Budapest).
        Példa:
            add_event("user_action", {"action": "login"})
        """
        now_iso = datetime.now(ZoneInfo("Europe/Budapest")).isoformat()
        events = self._load()
        events.append({
            "timestamp": now_iso,
            "event_type": str(event_type),
            "data": data if isinstance(data, dict) else {"value": data},
        })
        self._save(events)

    def get_events(self, start_time: datetime, end_time: datetime) -> List[Dict]:
        """
        Események lekérdezése két időpont között (mindkét végpont benne van).
        Naiv datetime -> Europe/Budapest.
        """
        start = self._ensure_aware(start_time)
        end = self._ensure_aware(end_time)
        events = self._load()

        result: List[Dict] = []
        for e in events:
            try:
                ts = datetime.fromisoformat(e.get("timestamp", ""))
            except Exception:
                ts = None
            if ts is None:
                continue
            if start <= ts <= end:
                result.append(e)

        # időrend
        result.sort(key=lambda x: x["timestamp"])
        return result

    def get_last_events(self, count: int = 5) -> List[Dict]:
        """
        Legutóbbi N esemény (időrend szerint az utolsó N).
        """
        events = self._load()
        events.sort(key=lambda x: x["timestamp"])
        return events[-count:] if count > 0 else []
