# Console Digital Alarm Clock

This project is a console-based digital alarm clock written for Python 3.10 or higher. It stores alarms in `alarms.json`, keeps alarm management logic in `alarm_functions.py`, and uses `main.py` for terminal input, output, and control flow.

## How to Run

From the `alarm_clock` folder, run:

```bash
python main.py
```

On Windows, you can also double-click:

- `run_alarm_clock.bat` - starts the real interactive alarm clock.
- `run_demo.bat` - runs a quick scripted demo without changing `alarms.json`.
- `run_tests.bat` - runs the unit tests.

No third-party packages are required.

## Demo

To see the project work without using the interactive menu, run:

```bash
python demo.py
```

The demo creates its own `demo_alarms.json` file, adds alarms, disables and enables one, edits one, deletes one, triggers a current-time alarm, and snoozes it by 5 minutes.

## Menu Options

1. Set a new alarm - enter a time in `HH:MM` 24-hour format.
2. View all existing alarms - list saved alarms with ID, time, label, enabled status, and snooze status.
3. Enable an alarm - choose an alarm by number so it can trigger again.
4. Disable an alarm - choose an alarm by number so it is skipped without being deleted.
5. Edit an existing alarm - choose an alarm by number, then enter a new `HH:MM` time.
6. Delete an alarm - choose an alarm by number and remove it permanently.
7. Exit the program - stop the background alarm checker and close the application.

## Storage

Alarms are stored in `alarms.json` as a list of dictionaries. Each alarm includes:

- `id`: unique alarm ID
- `time`: scheduled time in `HH:MM` format
- `label`: alarm name
- `enabled`: whether the alarm can trigger
- `snoozed`: whether the alarm was last moved by snooze

When the program starts, it loads alarms from `alarms.json`. After every add, edit, delete, enable, disable, or snooze action, the file is written again immediately.

## Alarm Checking

`main.py` starts a background daemon thread that calls `check_alarm()` every 30 seconds. This lets the alarm checker keep polling while the main menu waits for user input.

When an alarm matches the current system time, it prints an alert and sounds the terminal bell. The user can then choose:

- Snooze - move the alarm 5 minutes later and re-enable it.
- Dismiss - delete the triggered alarm.

## Known Limitations

- Times use the local system clock and 24-hour `HH:MM` format only.
- The console UI can become visually crowded if an alarm rings while the user is typing at another prompt.
- Alarm times are checked at minute precision on a 30-second polling interval.
- Alarms are stored locally in one JSON file and are not synchronized across devices.
