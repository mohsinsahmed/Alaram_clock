"""Console user interface for the digital alarm clock application."""

from __future__ import annotations

import os
import threading
import time
from datetime import datetime

import alarm_functions


POLL_INTERVAL_SECONDS = 30


def clear_screen() -> None:
    """Clear the console window.

    Returns:
        None.
    """
    try:
        os.system("cls" if os.name == "nt" else "clear")
    except Exception as error:
        print(f"Could not clear the screen: {error}")


def show_current_time() -> None:
    """Display the current system date and time.

    Returns:
        None.
    """
    try:
        current_datetime = datetime.now().strftime("%A, %Y-%m-%d %H:%M:%S")
        print(f"Current date and time: {current_datetime}")
    except Exception as error:
        print(f"Could not display current time: {error}")


def display_menu() -> None:
    """Print the numbered menu options.

    Returns:
        None.
    """
    print("\nDigital Alarm Clock")
    print("1. Set a new alarm")
    print("2. View all existing alarms")
    print("3. Enable an alarm")
    print("4. Disable an alarm")
    print("5. Edit an existing alarm")
    print("6. Delete an alarm")
    print("7. Exit the program")


def get_user_choice() -> int:
    """Prompt for and validate the user's menu selection.

    Returns:
        A valid numbered menu choice from 1 through 7.
    """
    while True:
        try:
            choice_text = input("Enter your choice (1-7): ").strip()
            if not choice_text.isdigit():
                print("Invalid choice. Please enter a number from 1 to 7.")
                continue

            choice = int(choice_text)
            if choice < 1 or choice > 7:
                print("Invalid choice. Please enter a number from 1 to 7.")
                continue

            return choice
        except (EOFError, KeyboardInterrupt):
            print("\nInput interrupted. Exiting program.")
            return 7
        except Exception as error:
            print(f"Could not read your choice: {error}")


def prompt_alarm_time(prompt: str) -> str | None:
    """Prompt until the user enters a valid alarm time.

    Args:
        prompt: Text displayed before reading input.

    Returns:
        A valid HH:MM time string, or None when input is interrupted.
    """
    while True:
        try:
            alarm_time = input(prompt).strip()
            if alarm_functions.is_valid_time_format(alarm_time):
                return alarm_time
            print("Invalid time format. Please enter time as HH:MM, for example 07:30.")
        except (EOFError, KeyboardInterrupt):
            print("\nInput interrupted. Returning to the main menu.")
            return None
        except Exception as error:
            print(f"Could not read the alarm time: {error}")


def format_alarm(alarm: alarm_functions.Alarm, index: int) -> str:
    """Format one alarm for menu display.

    Args:
        alarm: Alarm dictionary to display.
        index: One-based display index.

    Returns:
        A human-readable alarm row.
    """
    status = "enabled" if alarm.get("enabled") else "disabled"
    snoozed = "snoozed" if alarm.get("snoozed") else "not snoozed"
    return (
        f"{index}. ID {alarm.get('id')} | {alarm.get('time')} | "
        f"{alarm.get('label')} | {status} | {snoozed}"
    )


def view_all_alarms() -> None:
    """Display all alarms currently stored by alarm_functions.py.

    Returns:
        None.
    """
    try:
        alarms = alarm_functions.get_all_alarms()
        if not alarms:
            print("No alarms are currently set.")
            return

        print("\nExisting alarms:")
        for index, alarm in enumerate(alarms, start=1):
            print(format_alarm(alarm, index))
    except Exception as error:
        print(f"Could not display alarms: {error}")


def choose_alarm_time(action: str) -> str | None:
    """Let the user select an alarm by index and return its time.

    Args:
        action: A short description of the action being performed.

    Returns:
        The selected alarm's HH:MM time, or None when the user cancels.
    """
    try:
        alarms = alarm_functions.get_all_alarms()
        if not alarms:
            print(f"No alarms are available to {action}.")
            return None

        view_all_alarms()

        while True:
            selected_text = input(
                f"Enter the alarm number to {action} (or 0 to cancel): "
            ).strip()

            if not selected_text.isdigit():
                print("Invalid selection. Please enter a numeric alarm index.")
                continue

            selected_index = int(selected_text)
            if selected_index == 0:
                print("Action cancelled.")
                return None

            if selected_index < 1 or selected_index > len(alarms):
                print("Alarm index out of range. Please try again.")
                continue

            return str(alarms[selected_index - 1]["time"])
    except (EOFError, KeyboardInterrupt):
        print("\nInput interrupted. Returning to the main menu.")
        return None
    except Exception as error:
        print(f"Could not select an alarm: {error}")
        return None


def handle_set_alarm() -> None:
    """Collect a new alarm time and call add_alarm().

    Returns:
        None.
    """
    alarm_time = prompt_alarm_time("Enter alarm time (HH:MM): ")
    if alarm_time is not None:
        alarm_functions.add_alarm(alarm_time)


def handle_enable_alarm() -> None:
    """Collect an alarm selection and call enable_alarm().

    Returns:
        None.
    """
    alarm_time = choose_alarm_time("enable")
    if alarm_time is not None:
        alarm_functions.enable_alarm(alarm_time)


def handle_disable_alarm() -> None:
    """Collect an alarm selection and call disable_alarm().

    Returns:
        None.
    """
    alarm_time = choose_alarm_time("disable")
    if alarm_time is not None:
        alarm_functions.disable_alarm(alarm_time)


def handle_edit_alarm() -> None:
    """Collect old and new alarm times and call edit_alarm().

    Returns:
        None.
    """
    old_time = choose_alarm_time("edit")
    if old_time is None:
        return

    new_time = prompt_alarm_time("Enter the new alarm time (HH:MM): ")
    if new_time is not None:
        alarm_functions.edit_alarm(old_time, new_time)


def handle_delete_alarm() -> None:
    """Collect an alarm selection and call delete_alarm().

    Returns:
        None.
    """
    alarm_time = choose_alarm_time("delete")
    if alarm_time is not None:
        alarm_functions.delete_alarm(alarm_time)


def pause_after_action() -> None:
    """Pause after a menu action so messages remain visible.

    Returns:
        None.
    """
    try:
        input("\nPress Enter to continue...")
    except (EOFError, KeyboardInterrupt):
        print()
    except Exception as error:
        print(f"Could not pause for input: {error}")


def process_choice(choice: int) -> bool:
    """Route a validated menu choice to the correct action.

    Args:
        choice: Menu choice from get_user_choice().

    Returns:
        True to continue the main loop, or False to exit.
    """
    try:
        if choice == 1:
            handle_set_alarm()
        elif choice == 2:
            view_all_alarms()
        elif choice == 3:
            handle_enable_alarm()
        elif choice == 4:
            handle_disable_alarm()
        elif choice == 5:
            handle_edit_alarm()
        elif choice == 6:
            handle_delete_alarm()
        elif choice == 7:
            return False
        else:
            print("Invalid choice. Please try again.")

        pause_after_action()
        return True
    except Exception as error:
        print(f"Could not process your choice: {error}")
        pause_after_action()
        return True


def alarm_monitor(stop_event: threading.Event) -> None:
    """Run check_alarm() repeatedly on a background daemon thread.

    Args:
        stop_event: Event used to stop the monitor when the program exits.

    Returns:
        None.
    """
    while not stop_event.is_set():
        try:
            triggered_alarm = alarm_functions.check_alarm()
            if triggered_alarm is not None:
                response = alarm_functions.ring_alarm(triggered_alarm)
                if response == "snooze":
                    alarm_functions.snooze_alarm(triggered_alarm)
                else:
                    alarm_functions.delete_alarm(str(triggered_alarm["time"]))
        except Exception as error:
            print(f"Alarm monitor error: {error}")

        stop_event.wait(POLL_INTERVAL_SECONDS)


def start_alarm_thread(stop_event: threading.Event) -> threading.Thread:
    """Start the daemon thread that polls for due alarms.

    Args:
        stop_event: Event shared with the background monitor.

    Returns:
        The started Thread object.
    """
    thread = threading.Thread(
        target=alarm_monitor,
        args=(stop_event,),
        daemon=True,
        name="alarm-monitor",
    )
    thread.start()
    return thread


def main() -> None:
    """Run the main console loop for the alarm clock application.

    Returns:
        None.
    """
    alarm_functions.load_alarms()
    stop_event = threading.Event()
    monitor_thread = start_alarm_thread(stop_event)

    try:
        running = True
        while running:
            clear_screen()
            show_current_time()
            display_menu()
            choice = get_user_choice()
            running = process_choice(choice)
    except Exception as error:
        print(f"Unexpected program error: {error}")
    finally:
        stop_event.set()
        monitor_thread.join(timeout=1)
        print("Goodbye.")


if __name__ == "__main__":
    main()
