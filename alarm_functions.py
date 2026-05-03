"""Alarm management, persistence, checking, and snooze behavior."""

from __future__ import annotations

import json
import os
import threading
from datetime import datetime, timedelta
from typing import Any


Alarm = dict[str, Any]

ALARMS_FILE = os.path.join(os.path.dirname(__file__), "alarms.json")
SNOOZE_MINUTES = 5

ALARMS: list[Alarm] = []
_alarm_lock = threading.RLock()
_current_triggered_alarm_id: int | None = None


def _copy_alarm(alarm: Alarm) -> Alarm:
    """Return a shallow copy of one alarm dictionary."""
    return dict(alarm)


def _parse_alarm_time(time: str) -> str | None:
    """Validate and normalize a time string to HH:MM.

    Args:
        time: User-provided time text.

    Returns:
        A normalized HH:MM string, or None when parsing fails.
    """
    try:
        return datetime.strptime(time.strip(), "%H:%M").strftime("%H:%M")
    except (AttributeError, ValueError):
        return None


def is_valid_time_format(time: str) -> bool:
    """Check whether a time string follows the HH:MM 24-hour format.

    Args:
        time: User-provided time text.

    Returns:
        True when the time can be parsed as HH:MM, otherwise False.
    """
    return _parse_alarm_time(time) is not None


def _next_alarm_id() -> int:
    """Compute the next unique alarm ID.

    Returns:
        The next integer ID based on the current in-memory alarms.
    """
    if not ALARMS:
        return 1

    valid_ids = [
        alarm.get("id")
        for alarm in ALARMS
        if isinstance(alarm.get("id"), int)
    ]
    return (max(valid_ids) + 1) if valid_ids else 1


def _sanitize_alarm(raw_alarm: Any, fallback_id: int) -> Alarm | None:
    """Convert loaded JSON data into a valid alarm dictionary.

    Args:
        raw_alarm: One item loaded from JSON.
        fallback_id: ID to use if the item has no valid ID.

    Returns:
        A sanitized alarm dictionary, or None when the item is invalid.
    """
    if not isinstance(raw_alarm, dict):
        return None

    normalized_time = _parse_alarm_time(str(raw_alarm.get("time", "")))
    if normalized_time is None:
        return None

    alarm_id = raw_alarm.get("id")
    if not isinstance(alarm_id, int):
        alarm_id = fallback_id

    label = raw_alarm.get("label")
    if not isinstance(label, str) or not label.strip():
        label = f"Alarm {normalized_time}"

    return {
        "id": alarm_id,
        "time": normalized_time,
        "label": label.strip(),
        "enabled": bool(raw_alarm.get("enabled", True)),
        "snoozed": bool(raw_alarm.get("snoozed", False)),
    }


def load_alarms() -> list[Alarm]:
    """Load alarms from alarms.json into memory.

    Returns:
        A copy of the loaded alarm list. Invalid file contents are replaced
        with an empty alarm list.
    """
    global ALARMS

    with _alarm_lock:
        if not os.path.exists(ALARMS_FILE):
            ALARMS = []
            save_alarms()
            return get_all_alarms()

        try:
            with open(ALARMS_FILE, "r", encoding="utf-8") as file:
                raw_alarms = json.load(file)
        except (OSError, json.JSONDecodeError) as error:
            print(f"Could not load alarms: {error}")
            ALARMS = []
            save_alarms()
            return get_all_alarms()

        if not isinstance(raw_alarms, list):
            print("Alarm storage was not a list. Starting with no alarms.")
            ALARMS = []
            save_alarms()
            return get_all_alarms()

        sanitized_alarms: list[Alarm] = []
        used_ids: set[int] = set()

        for index, raw_alarm in enumerate(raw_alarms, start=1):
            alarm = _sanitize_alarm(raw_alarm, index)
            if alarm is None:
                continue

            while alarm["id"] in used_ids:
                alarm["id"] = int(alarm["id"]) + 1

            used_ids.add(int(alarm["id"]))
            sanitized_alarms.append(alarm)

        ALARMS = sanitized_alarms
        save_alarms()
        return get_all_alarms()


def save_alarms() -> bool:
    """Write the current in-memory alarms to alarms.json.

    Returns:
        True when the file is written successfully, otherwise False.
    """
    try:
        with _alarm_lock:
            with open(ALARMS_FILE, "w", encoding="utf-8") as file:
                json.dump(ALARMS, file, indent=4)
        return True
    except OSError as error:
        print(f"Could not save alarms: {error}")
        return False


def get_all_alarms() -> list[Alarm]:
    """Return all alarms currently stored in memory.

    Returns:
        A list of alarm dictionary copies.
    """
    with _alarm_lock:
        return [_copy_alarm(alarm) for alarm in ALARMS]


def _find_alarm_by_time(time: str) -> Alarm | None:
    """Find the first alarm matching a scheduled time.

    Args:
        time: Time in HH:MM format.

    Returns:
        The matching in-memory alarm dictionary, or None when not found.
    """
    normalized_time = _parse_alarm_time(time)
    if normalized_time is None:
        return None

    for alarm in ALARMS:
        if alarm.get("time") == normalized_time:
            return alarm
    return None


def _find_alarm_by_id(alarm_id: int) -> Alarm | None:
    """Find an alarm by its unique ID.

    Args:
        alarm_id: Unique alarm ID.

    Returns:
        The matching in-memory alarm dictionary, or None when not found.
    """
    for alarm in ALARMS:
        if alarm.get("id") == alarm_id:
            return alarm
    return None


def _time_exists(time: str, excluded_id: int | None = None) -> bool:
    """Check whether another alarm already uses a time.

    Args:
        time: Time in HH:MM format.
        excluded_id: Optional alarm ID to ignore while checking.

    Returns:
        True when a different alarm already uses the time.
    """
    normalized_time = _parse_alarm_time(time)
    if normalized_time is None:
        return False

    for alarm in ALARMS:
        if alarm.get("id") == excluded_id:
            continue
        if alarm.get("time") == normalized_time:
            return True
    return False


def add_alarm(time: str) -> Alarm | None:
    """Create and store a new enabled alarm.

    Args:
        time: Scheduled alarm time in HH:MM 24-hour format.

    Returns:
        The created alarm dictionary, or None if the alarm could not be added.
    """
    try:
        normalized_time = _parse_alarm_time(time)
        if normalized_time is None:
            print("Invalid time format. Please use HH:MM in 24-hour format.")
            return None

        with _alarm_lock:
            if _time_exists(normalized_time):
                print(f"An alarm for {normalized_time} already exists.")
                return None

            alarm = {
                "id": _next_alarm_id(),
                "time": normalized_time,
                "label": f"Alarm {normalized_time}",
                "enabled": True,
                "snoozed": False,
            }
            ALARMS.append(alarm)
            save_alarms()

        print(f"Alarm set for {normalized_time}.")
        return _copy_alarm(alarm)
    except Exception as error:
        print(f"Could not add alarm: {error}")
        return None


def edit_alarm(old_time: str, new_time: str) -> Alarm | None:
    """Update an existing alarm's scheduled time.

    Args:
        old_time: Current time of the alarm to update, in HH:MM format.
        new_time: New scheduled time for the alarm, in HH:MM format.

    Returns:
        The updated alarm dictionary, or None if the alarm could not be edited.
    """
    try:
        normalized_old_time = _parse_alarm_time(old_time)
        normalized_new_time = _parse_alarm_time(new_time)

        if normalized_old_time is None or normalized_new_time is None:
            print("Invalid time format. Please use HH:MM in 24-hour format.")
            return None

        with _alarm_lock:
            alarm = _find_alarm_by_time(normalized_old_time)
            if alarm is None:
                print(f"No alarm found for {normalized_old_time}.")
                return None

            if _time_exists(normalized_new_time, int(alarm["id"])):
                print(f"Another alarm already uses {normalized_new_time}.")
                return None

            alarm["time"] = normalized_new_time
            save_alarms()

        print(f"Alarm updated from {normalized_old_time} to {normalized_new_time}.")
        return _copy_alarm(alarm)
    except Exception as error:
        print(f"Could not edit alarm: {error}")
        return None


def delete_alarm(time: str) -> bool:
    """Permanently remove an alarm matching a scheduled time.

    Args:
        time: Scheduled alarm time in HH:MM format.

    Returns:
        True when an alarm is deleted, otherwise False.
    """
    try:
        normalized_time = _parse_alarm_time(time)
        if normalized_time is None:
            print("Invalid time format. Please use HH:MM in 24-hour format.")
            return False

        with _alarm_lock:
            alarm = _find_alarm_by_time(normalized_time)
            if alarm is None:
                print(f"No alarm found for {normalized_time}.")
                return False

            alarm_id = alarm["id"]
            ALARMS[:] = [
                saved_alarm
                for saved_alarm in ALARMS
                if saved_alarm.get("id") != alarm_id
            ]
            save_alarms()

        print(f"Alarm for {normalized_time} deleted.")
        return True
    except Exception as error:
        print(f"Could not delete alarm: {error}")
        return False


def enable_alarm(time: str) -> bool:
    """Enable an existing alarm so it can trigger again.

    Args:
        time: Scheduled alarm time in HH:MM format.

    Returns:
        True when an alarm is enabled, otherwise False.
    """
    try:
        normalized_time = _parse_alarm_time(time)
        if normalized_time is None:
            print("Invalid time format. Please use HH:MM in 24-hour format.")
            return False

        with _alarm_lock:
            alarm = _find_alarm_by_time(normalized_time)
            if alarm is None:
                print(f"No alarm found for {normalized_time}.")
                return False

            alarm["enabled"] = True
            save_alarms()

        print(f"Alarm for {normalized_time} enabled.")
        return True
    except Exception as error:
        print(f"Could not enable alarm: {error}")
        return False


def disable_alarm(time: str) -> bool:
    """Disable an existing alarm without deleting it.

    Args:
        time: Scheduled alarm time in HH:MM format.

    Returns:
        True when an alarm is disabled, otherwise False.
    """
    try:
        normalized_time = _parse_alarm_time(time)
        if normalized_time is None:
            print("Invalid time format. Please use HH:MM in 24-hour format.")
            return False

        with _alarm_lock:
            alarm = _find_alarm_by_time(normalized_time)
            if alarm is None:
                print(f"No alarm found for {normalized_time}.")
                return False

            alarm["enabled"] = False
            save_alarms()

        print(f"Alarm for {normalized_time} disabled.")
        return True
    except Exception as error:
        print(f"Could not disable alarm: {error}")
        return False


def check_alarm() -> Alarm | None:
    """Check whether any enabled alarm matches the current system time.

    Returns:
        The matching alarm dictionary when an alarm is due, otherwise None.
    """
    global _current_triggered_alarm_id

    try:
        current_time = datetime.now().strftime("%H:%M")

        with _alarm_lock:
            for alarm in ALARMS:
                if alarm.get("enabled") is True and alarm.get("time") == current_time:
                    alarm["enabled"] = False
                    alarm["snoozed"] = False
                    _current_triggered_alarm_id = int(alarm["id"])
                    save_alarms()
                    return _copy_alarm(alarm)
        return None
    except Exception as error:
        print(f"Could not check alarms: {error}")
        return None


def _get_triggered_alarm(alarm: Alarm | None = None) -> Alarm | None:
    """Resolve the active triggered alarm.

    Args:
        alarm: Optional alarm dictionary supplied by the caller.

    Returns:
        The matching in-memory alarm dictionary, or None when unavailable.
    """
    if alarm is not None and isinstance(alarm.get("id"), int):
        return _find_alarm_by_id(int(alarm["id"]))

    if _current_triggered_alarm_id is None:
        return None

    return _find_alarm_by_id(_current_triggered_alarm_id)


def ring_alarm(alarm: Alarm | None = None) -> str:
    """Print an alarm alert and ask the user to snooze or dismiss.

    Args:
        alarm: Optional triggered alarm dictionary. If omitted, the most
        recently triggered alarm is used.

    Returns:
        The selected action: "snooze" or "dismiss".
    """
    try:
        with _alarm_lock:
            triggered_alarm = _get_triggered_alarm(alarm)
            if triggered_alarm is not None:
                label = str(triggered_alarm.get("label", "Alarm"))
                alarm_time = str(triggered_alarm.get("time", "unknown"))
            else:
                label = "Alarm"
                alarm_time = "unknown"

        print("\n\a" + "=" * 40)
        print(f"ALARM RINGING: {label} ({alarm_time})")
        print("=" * 40)

        while True:
            response = input("Choose [1] Snooze or [2] Dismiss: ").strip().lower()
            if response in {"1", "s", "snooze"}:
                return "snooze"
            if response in {"2", "d", "dismiss"}:
                return "dismiss"
            print("Invalid response. Please enter 1 for Snooze or 2 for Dismiss.")
    except (EOFError, KeyboardInterrupt):
        print("\nAlarm response interrupted. Dismissing alarm.")
        return "dismiss"
    except Exception as error:
        print(f"Could not ring alarm: {error}")
        return "dismiss"


def snooze_alarm(alarm: Alarm | None = None) -> Alarm | None:
    """Delay the triggered alarm by the fixed snooze duration.

    Args:
        alarm: Optional triggered alarm dictionary. If omitted, the most
        recently triggered alarm is used.

    Returns:
        The updated alarm dictionary, or None when snooze could not be applied.
    """
    global _current_triggered_alarm_id

    try:
        with _alarm_lock:
            triggered_alarm = _get_triggered_alarm(alarm)
            if triggered_alarm is None:
                print("No triggered alarm is available to snooze.")
                return None

            old_time = str(triggered_alarm.get("time", ""))
            try:
                new_time = (
                    datetime.strptime(old_time, "%H:%M")
                    + timedelta(minutes=SNOOZE_MINUTES)
                ).strftime("%H:%M")
            except ValueError:
                print("Triggered alarm has an invalid time and cannot be snoozed.")
                return None

            triggered_alarm["time"] = new_time
            triggered_alarm["enabled"] = True
            triggered_alarm["snoozed"] = True
            _current_triggered_alarm_id = None
            save_alarms()

        print(f"Alarm snoozed until {new_time}.")
        return _copy_alarm(triggered_alarm)
    except Exception as error:
        print(f"Could not snooze alarm: {error}")
        return None
