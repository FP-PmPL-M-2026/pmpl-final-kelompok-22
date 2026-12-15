from datetime import datetime, timedelta
import json
from pathlib import Path
import textwrap


DATA_FILE = Path("activities.json")

CATEGORIES = [
    "Assignment",
    "Course",
    "Spiritual",
    "Institute",
    "Faculty",
    "Department",
    "Personal",
]
CATEGORY_RANK = {name: idx for idx, name in enumerate(CATEGORIES)}


def load_activities(file_path: Path = DATA_FILE) -> list[dict]:
    """Load saved activities from JSON storage when the app starts (R8)."""
    if not file_path.exists():
        return []
    try:
        with file_path.open("r", encoding="utf-8") as file:
            data = json.load(file)
        return data if isinstance(data, list) else []
    except (json.JSONDecodeError, OSError):
        return []


def save_activities(activities: list[dict], file_path: Path = DATA_FILE) -> None:
    """Persist activities to JSON storage (R8)."""
    with file_path.open("w", encoding="utf-8") as file:
        json.dump(activities, file, indent=2, ensure_ascii=False)


def _parse_dt(date_str: str, time_str: str) -> datetime:
    """Parse 'YYYY-MM-DD' and 'HH:MM' into a datetime object."""
    return datetime.strptime(f"{date_str} {time_str}", "%Y-%m-%d %H:%M")


def _to_minutes(time_str: str) -> int:
    """Convert 'HH:MM' into minutes since midnight for easy overlap checks."""
    hours, minutes = map(int, time_str.split(":"))
    return hours * 60 + minutes


def is_urgent(activity: dict, now: datetime | None = None) -> bool:
    """Return True if the activity is within 72 hours of current time or past (R3)."""
    current = now or datetime.now()
    target = _parse_dt(activity["date"], activity["start"])
    diff = target - current
    return timedelta(0) <= diff <= timedelta(hours=72) or diff < timedelta(0)


def _is_busy_day(date_str: str, activities: list[dict]) -> bool:
    """A day is busy if it has >= 1 Important activity or >= 2 activities total."""
    same_day = [a for a in activities if a["date"] == date_str]
    has_important = any(bool(a.get("important")) for a in same_day)
    return has_important or len(same_day) >= 2


def classify_quadrant(
    activity: dict, activities: list[dict], now: datetime | None = None
) -> str:
    """Classify an activity into DO, DECIDE, DELEGATE, or DELETE (R4)."""
    important = bool(activity.get("important"))
    urgent = is_urgent(activity, now=now)

    if important and urgent:
        return "DO"
    if important and not urgent:
        return "DECIDE"
    if not important and urgent:
        if activity.get("category") == "Personal" and _is_busy_day(
            activity["date"], activities
        ):
            return "DELETE"
        return "DELEGATE"
    return "DELETE"


def _activity_sort_key(activity: dict) -> tuple:
    """Sort chronologically by start/end datetime, then by category priority (R5)."""
    return (
        _parse_dt(activity["date"], activity["start"]),
        _parse_dt(activity["date"], activity["end"]),
        CATEGORY_RANK.get(activity.get("category", ""), len(CATEGORIES)),
        activity.get("title", "").lower(),
    )


def sort_activities(activities: list[dict]) -> list[dict]:
    """Return a sorted copy of activities according to R5."""
    return sorted(activities, key=_activity_sort_key)


def _activities_conflict(a: dict, b: dict) -> bool:
    """Return True if two activities on the same date conflict."""
    if a["date"] != b["date"]:
        return False
    if a.get("type") == "deadline" or b.get("type") == "deadline":
        return True
    start_a, end_a = _to_minutes(a["start"]), _to_minutes(a["end"])
    start_b, end_b = _to_minutes(b["start"]), _to_minutes(b["end"])
    return start_a < end_b and start_b < end_a


def find_conflicts(activities: list[dict]) -> list[tuple[int, int]]:
    """Find pairs of activity indices that conflict on the same date (R6)."""
    conflicts: list[tuple[int, int]] = []
    total = len(activities)
    for i in range(total):
        for j in range(i + 1, total):
            if _activities_conflict(activities[i], activities[j]):
                conflicts.append((i, j))
    return conflicts


def _prompt_category(default: str | None = None) -> str:
    print("Categories:", ", ".join(CATEGORIES))
    suffix = f" [{default}]" if default else ""
    while True:
        raw = input(f"Category{suffix}: ").strip()
        if not raw and default:
            return default
        matched = next((c for c in CATEGORIES if c.lower() == raw.lower()), None)
        if matched:
            return matched
        print("Invalid category. Choose from:", ", ".join(CATEGORIES))


def _prompt_type(default: str | None = None) -> str:
    suffix = f" [{default}]" if default else ""
    while True:
        raw = input(f"Type (event/deadline){suffix}: ").strip().lower()
        if not raw and default:
            return default
        if raw in ("event", "deadline"):
            return raw
        print("Invalid type. Enter 'event' or 'deadline'.")


def _prompt_date(default: str | None = None) -> str:
    suffix = f" [{default}]" if default else ""
    while True:
        raw = input(f"Date (YYYY-MM-DD){suffix}: ").strip()
        if not raw and default:
            return default
        try:
            datetime.strptime(raw, "%Y-%m-%d")
            return raw
        except ValueError:
            print("Invalid date format. Use YYYY-MM-DD.")


def _prompt_time(label: str, default: str | None = None) -> str:
    suffix = f" [{default}]" if default else ""
    while True:
        raw = input(f"{label} (HH:MM){suffix}: ").strip()
        if not raw and default:
            return default
        try:
            datetime.strptime(raw, "%H:%M")
            return raw
        except ValueError:
            print("Invalid time format. Use HH:MM (24-hour).")


def _prompt_important(default: bool | None = None) -> bool:
    default_hint = ""
    if default is not None:
        default_hint = " [y]" if default else " [n]"
    while True:
        raw = input(f"Important? (y/n){default_hint}: ").strip().lower()
        if not raw and default is not None:
            return default
        if raw in ("y", "yes", "true", "1"):
            return True
        if raw in ("n", "no", "false", "0"):
            return False
        print("Please enter y or n.")


def _collect_activity_data(existing: dict | None = None) -> dict:
    """Collect and validate activity fields for adding or editing."""
    if existing:
        print("Press Enter to keep the current value in brackets.")

    title = ""
    while not title:
        prompt = f"Title [{existing['title']}]: " if existing else "Title: "
        raw = input(prompt).strip()
        title = raw if raw else (existing["title"] if existing else "")
        if not title:
            print("Title cannot be empty.")

    category = _prompt_category(existing["category"] if existing else None)
    act_type = _prompt_type(existing.get("type") if existing else None)
    date_str = _prompt_date(existing["date"] if existing else None)

    if act_type == "deadline":
        start_str = "23:59"
        end_str = "23:59"
        print("Deadline time set to 23:59.")
    else:
        default_start = (
            existing["start"]
            if existing and existing.get("type") == "event"
            else None
        )
        default_end = (
            existing["end"]
            if existing and existing.get("type") == "event"
            else None
        )
        while True:
            start_str = _prompt_time("Start time", default=default_start)
            end_str = _prompt_time("End time", default=default_end)
            if _to_minutes(start_str) < _to_minutes(end_str):
                break
            print("End time must be after start time.")

    important = _prompt_important(
        bool(existing.get("important")) if existing else None
    )
    return {
        "title": title,
        "category": category,
        "type": act_type,
        "date": date_str,
        "start": start_str,
        "end": end_str,
        "important": important,
    }


def _print_conflict_warnings(
    activities: list[dict], conflicts: list[tuple[int, int]]
) -> None:
    for i, j in conflicts:
        a, b = activities[i], activities[j]
        print(
            f"[CONFLICT] '{a['title']}' ({a['start']}-{a['end']}) conflicts with "
            f"'{b['title']}' ({b['start']}-{b['end']}) on {a['date']}."
        )


def add_activity(activities: list[dict]) -> None:
    """Add a new activity, save it, and warn if conflicts occur (R1, R6, R8)."""
    new_item = _collect_activity_data()
    activities.append(new_item)
    save_activities(activities)
    print(f"Added '{new_item['title']}'.")

    conflicts = find_conflicts(activities)
    new_idx = len(activities) - 1
    related = [(i, j) for (i, j) in conflicts if i == new_idx or j == new_idx]
    _print_conflict_warnings(activities, related)


def _format_activity_line(idx: int, act: dict) -> str:
    imp_label = "Important" if act.get("important") else "Not Important"
    time_info = (
        f"Deadline {act['end']}"
        if act.get("type") == "deadline"
        else f"{act['start']}-{act['end']}"
    )
    return (
        f"{idx}. [{act['category']}] {act['title']} | {act['date']} "
        f"({time_info}) | {imp_label}"
    )


def list_activities(activities: list[dict]) -> None:
    """Display all saved activities or a message when empty (R2, R8)."""
    if not activities:
        print("No activities found")
        return

    for idx, act in enumerate(activities, start=1):
        print(_format_activity_line(idx, act))


def _wrap_cell_items(items: list[str], width: int) -> list[str]:
    """Wrap cell strings cleanly without truncating tags like [CONFLICT]."""
    wrapped_lines: list[str] = []
    for item in items:
        chunks = textwrap.wrap(
            item,
            width=width,
            break_long_words=True,
            break_on_hyphens=False,
        )
        wrapped_lines.extend(chunks if chunks else [""])
    return wrapped_lines or [""]


def show_matrix(activities: list[dict]) -> None:
    """Display activities in a 2x2 Eisenhower Matrix grid with wrapping (R3-R6)."""
    if not activities:
        print("No activities to rank. Add an activity first")
        return

    conflicts = find_conflicts(activities)
    conflicted_indices = {idx for pair in conflicts for idx in pair}
    now = datetime.now()

    grouped: dict[str, list[tuple[int, dict]]] = {
        "DO": [],
        "DECIDE": [],
        "DELEGATE": [],
        "DELETE": [],
    }
    for idx, act in enumerate(activities):
        q = classify_quadrant(act, activities, now=now)
        grouped[q].append((idx, act))

    col_width = 56
    quadrant_lines: dict[str, list[str]] = {}

    for q_name, pairs in grouped.items():
        sorted_pairs = sorted(pairs, key=lambda pair: _activity_sort_key(pair[1]))
        if not sorted_pairs:
            raw_items = ["(empty)"]
        else:
            raw_items = []
            for rank, (orig_idx, act) in enumerate(sorted_pairs, start=1):
                tag = " [CONFLICT]" if orig_idx in conflicted_indices else ""
                raw_items.append(
                    f"{rank}. [{act['category']}] {act['title']} "
                    f"({act['date']} {act['start']}-{act['end']}){tag}"
                )
        quadrant_lines[q_name] = _wrap_cell_items(raw_items, col_width)

    def _print_row(
        left_title: str, left_lines: list[str], right_title: str, right_lines: list[str]
    ) -> None:
        max_lines = max(len(left_lines), len(right_lines), 1)
        top = f"+{'-' * (col_width + 2)}+{'-' * (col_width + 2)}+"
        header = f"| {left_title[:col_width].ljust(col_width)} | {right_title[:col_width].ljust(col_width)} |"
        sep = f"+{'=' * (col_width + 2)}+{'=' * (col_width + 2)}+"
        print(top)
        print(header)
        print(sep)
        for i in range(max_lines):
            l_txt = (left_lines[i] if i < len(left_lines) else "").ljust(col_width)
            r_txt = (right_lines[i] if i < len(right_lines) else "").ljust(col_width)
            print(f"| {l_txt} | {r_txt} |")
        print(top)

    print("\n=== EISENHOWER MATRIX ===")
    _print_row(
        "DO (Important + Urgent)",
        quadrant_lines["DO"],
        "DECIDE (Important + Not Urgent)",
        quadrant_lines["DECIDE"],
    )
    _print_row(
        "DELEGATE (Not Imp + Urgent)",
        quadrant_lines["DELEGATE"],
        "DELETE (Not Imp + Not Urgent / Busy Personal)",
        quadrant_lines["DELETE"],
    )


def _parse_index(arg: str, total: int) -> int | None:
    """Convert a 1-based user input number into a 0-based list index."""
    try:
        num = int(arg)
    except ValueError:
        print("Please enter a valid activity number")
        return None
    if num < 1 or num > total:
        print("Activity not found")
        return None
    return num - 1


def edit_activity(activities: list[dict], arg: str) -> None:
    """Edit an existing activity, re-check conflicts, and save (R1, R6, R7, R8)."""
    if not activities:
        print("No activities found")
        return
    idx = _parse_index(arg, len(activities))
    if idx is None:
        return

    updated = _collect_activity_data(existing=activities[idx])
    activities[idx] = updated
    save_activities(activities)
    print(f"Activity {idx + 1} updated")

    conflicts = find_conflicts(activities)
    related = [(i, j) for (i, j) in conflicts if i == idx or j == idx]
    _print_conflict_warnings(activities, related)


def delete_activity(activities: list[dict], arg: str) -> None:
    """Show activity details and delete after explicit confirmation (R7, R8)."""
    if not activities:
        print("No activities found")
        return
    idx = _parse_index(arg, len(activities))
    if idx is None:
        return

    target = activities[idx]
    print("Activity to delete:")
    print(f"  {_format_activity_line(idx + 1, target)}")
    while True:
        confirm = input(
            "Are you sure you want to delete this activity? (yes/no): "
        ).strip().lower()
        if confirm in ("yes", "y"):
            activities.pop(idx)
            save_activities(activities)
            print(f"Activity {idx + 1} deleted")
            return
        if confirm in ("no", "n"):
            print("Deletion cancelled.")
            return
        print("Please type 'yes' or 'no'.")


def main() -> None:
    """Run the interactive Matrixcal CLI loop."""
    activities = load_activities()
    print(
        "Matrixcal ready. Type 'add', 'list', 'matrix', "
        "'edit <n>', 'delete <n>', or 'exit'."
    )

    while True:
        try:
            raw = input("\nmatrixcal> ").strip()
        except (EOFError, KeyboardInterrupt):
            save_activities(activities)
            print("\nSaved and exited.")
            break

        if not raw:
            continue

        parts = raw.split(maxsplit=1)
        cmd = parts[0].lower()
        arg = parts[1].strip() if len(parts) > 1 else ""

        if cmd == "add":
            add_activity(activities)
        elif cmd == "list":
            list_activities(activities)
        elif cmd == "matrix":
            show_matrix(activities)
        elif cmd == "edit":
            edit_activity(activities, arg)
        elif cmd == "delete":
            delete_activity(activities, arg)
        elif cmd == "exit":
            save_activities(activities)
            print("Saved and exited.")
            break
        else:
            print(
                "Unknown command. Available: add, list, matrix, "
                "edit <number>, delete <number>, exit"
            )


if __name__ == "__main__":
    main()