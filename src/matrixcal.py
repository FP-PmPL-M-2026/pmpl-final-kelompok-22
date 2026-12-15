from datetime import datetime, timedelta
import json
from pathlib import Path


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
    """Return True if the activity is within 72 hours (or already past) (R3)."""
    current = now or datetime.now()
    return _parse_dt(activity["date"], activity["start"]) - current <= timedelta(hours=72)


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
        CATEGORY_RANK.get(activity.get("category", ""), len(CATEGORIES)),
        _parse_dt(activity["date"], activity["end"]),
        activity.get("title", "").lower(),
)


def sort_activities(activities: list[dict]) -> list[dict]:
    """Return a sorted copy of activities according to R5."""
    return sorted(activities, key=_activity_sort_key)


def find_conflicts(activities: list[dict]) -> list[tuple[int, int]]:
    """Find pairs of activity indices that overlap on the same date (R6)."""
    conflicts: list[tuple[int, int]] = []
    total = len(activities)
    for i in range(total):
        for j in range(i + 1, total):
            a, b = activities[i], activities[j]
            if a["date"] != b["date"]:
                continue
            start_a, end_a = _to_minutes(a["start"]), _to_minutes(a["end"])
            start_b, end_b = _to_minutes(b["start"]), _to_minutes(b["end"])
            if start_a < end_b and start_b < end_a:
                conflicts.append((i, j))
    return conflicts


def _prompt_category() -> str:
    print("Categories:", ", ".join(CATEGORIES))
    while True:
        raw = input("Category: ").strip()
        matched = next((c for c in CATEGORIES if c.lower() == raw.lower()), None)
        if matched:
            return matched
        print("Invalid category. Choose from:", ", ".join(CATEGORIES))


def _prompt_type() -> str:
    while True:
        raw = input("Type (event/deadline): ").strip().lower()
        if raw in ("event", "deadline"):
            return raw
        print("Invalid type. Enter 'event' or 'deadline'.")


def _prompt_date() -> str:
    while True:
        raw = input("Date (YYYY-MM-DD): ").strip()
        try:
            datetime.strptime(raw, "%Y-%m-%d")
            return raw
        except ValueError:
            print("Invalid date format. Use YYYY-MM-DD.")


def _prompt_time(label: str) -> str:
    while True:
        raw = input(f"{label} (HH:MM): ").strip()
        try:
            datetime.strptime(raw, "%H:%M")
            return raw
        except ValueError:
            print("Invalid time format. Use HH:MM (24-hour).")


def _prompt_important() -> bool:
    while True:
        raw = input("Important? (y/n): ").strip().lower()
        if raw in ("y", "yes", "true", "1"):
            return True
        if raw in ("n", "no", "false", "0"):
            return False
        print("Please enter y or n.")


def _collect_activity_data(existing: dict | None = None) -> dict:
    """Collect and validate activity fields for adding or editing."""
    title = ""
    while not title:
        prompt = f"Title [{existing['title']}]: " if existing else "Title: "
        raw = input(prompt).strip()
        title = raw if raw else (existing["title"] if existing else "")
        if not title:
            print("Title cannot be empty.")

    category = _prompt_category()
    act_type = _prompt_type()
    date_str = _prompt_date()

    if act_type == "deadline":
        start_str = "23:59"
        end_str = "23:59"
        print("Deadline time set to 23:59.")
    else:
        while True:
            start_str = _prompt_time("Start time")
            end_str = _prompt_time("End time")
            if _to_minutes(start_str) < _to_minutes(end_str):
                break
            print("End time must be after start time.")

    important = _prompt_important()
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
            f"[CONFLICT] '{a['title']}' ({a['start']}-{a['end']}) overlaps with "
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


def list_activities(activities: list[dict]) -> None:
    """Display all saved activities or a message when empty (R2, R8)."""
    if not activities:
        print("No activities found")
        return

    for idx, act in enumerate(activities, start=1):
        imp_label = "Important" if act.get("important") else "Not Important"
        time_info = (
            f"Deadline {act['end']}"
            if act.get("type") == "deadline"
            else f"{act['start']}-{act['end']}"
        )
        print(
            f"{idx}. [{act['category']}] {act['title']} | {act['date']} "
            f"({time_info}) | {imp_label}"
        )


def _format_cell_item(rank: int, act: dict, conflicted: bool) -> str:
    tag = " [CONFLICT]" if conflicted else ""
    return (
        f"{rank}. [{act['category']}] {act['title']} "
        f"({act['date']} {act['start']}-{act['end']}){tag}"
    )


def show_matrix(activities: list[dict]) -> None:
    """Display activities in a 2x2 Eisenhower Matrix grid (R3-R6)."""
    if not activities:
        print("No activities to rank. Add an activity first")
        return

    conflicts = find_conflicts(activities)
    conflicted_ids = {id(activities[i]) for pair in conflicts for i in pair}
    now = datetime.now()

    quadrants: dict[str, list[str]] = {
        "DO": [],
        "DECIDE": [],
        "DELEGATE": [],
        "DELETE": [],
    }
    grouped: dict[str, list[dict]] = {k: [] for k in quadrants}

    for act in activities:
        grouped[classify_quadrant(act, activities, now=now)].append(act)

    for q_name, items in grouped.items():
        ranked = sort_activities(items)
        if not ranked:
            quadrants[q_name] = ["(empty)"]
        else:
            quadrants[q_name] = [
                _format_cell_item(rank, act, id(act) in conflicted_ids)
                for rank, act in enumerate(ranked, start=1)
            ]

    col_width = 62

    def _print_row(left_title: str, left_items: list[str], right_title: str, right_items: list[str]) -> None:
        max_lines = max(len(left_items), len(right_items), 1)
        top = f"+{'-' * (col_width + 2)}+{'-' * (col_width + 2)}+"
        header = f"| {left_title.ljust(col_width)} | {right_title.ljust(col_width)} |"
        sep = f"+{'=' * (col_width + 2)}+{'=' * (col_width + 2)}+"
        print(top)
        print(header)
        print(sep)
        for i in range(max_lines):
            l_txt = (left_items[i] if i < len(left_items) else "")[:col_width].ljust(col_width)
            r_txt = (right_items[i] if i < len(right_items) else "")[:col_width].ljust(col_width)
            print(f"| {l_txt} | {r_txt} |")
        print(top)

    print("\n=== EISENHOWER MATRIX ===")
    _print_row(
        "DO (Important + Urgent)",
        quadrants["DO"],
        "DECIDE (Important + Not Urgent)",
        quadrants["DECIDE"],
    )
    _print_row(
        "DELEGATE (Not Imp + Urgent)",
        quadrants["DELEGATE"],
        "DELETE (Not Imp + Not Urgent)",
        quadrants["DELETE"],
    )


def _parse_index(arg: str, total: int) -> int | None:
    """Convert a 1-based user input number into a 0-based list index."""
    try:
        num = int(arg)
    except ValueError:
        print("Please provide a valid activity number.")
        return None
    if num < 1 or num > total:
        print(f"Activity number must be between 1 and {total}.")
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
    print(f"Updated activity #{idx + 1} ('{updated['title']}').")

    conflicts = find_conflicts(activities)
    related = [(i, j) for (i, j) in conflicts if i == idx or j == idx]
    _print_conflict_warnings(activities, related)


def delete_activity(activities: list[dict], arg: str) -> None:
    """Delete an activity after explicit yes/no confirmation (R7, R8)."""
    if not activities:
        print("No activities found")
        return
    idx = _parse_index(arg, len(activities))
    if idx is None:
        return

    target = activities[idx]
    while True:
        confirm = input(f"Delete '{target['title']}'? (yes/no): ").strip().lower()
        if confirm in ("yes", "y"):
            activities.pop(idx)
            save_activities(activities)
            print(f"Deleted '{target['title']}'.")
            return
        if confirm in ("no", "n"):
            print("Deletion cancelled.")
            return
        print("Please type 'yes' or 'no'.")


def main() -> None:
    """Run the interactive Matrixcal CLI loop."""
    activities = load_activities()
    print(
        "Matrixcal ready. Type 'add', 'list', 'matrix', 'edit <n>', 'delete <n>', or 'exit'."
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