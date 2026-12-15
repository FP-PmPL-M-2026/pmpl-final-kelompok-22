# Design: Matrixcal

## Commands

| Command | What it does | Example |
| :--- | :--- | :--- |
| `add` | Add a new activity (event with time range or deadline) and check for schedule conflicts | `add` |
| `list` | View all saved activities with number, category, name, date/deadline, and importance status | `list` |
| `matrix` | Display the prioritized Eisenhower Matrix (`DO`, `DECIDE`, `DELEGATE`, `DELETE`) | `matrix` |
| `edit <number>` | Edit an existing activity by its number and re-check schedule conflicts | `edit 2` |
| `delete <number>` | Delete an existing activity by its number after confirmation | `delete 1` |
| `exit` | Save and close the application | `exit` |

## Data Storage

Activities are saved in `activities.json` and loaded automatically when the app starts:
```json
[
{
"title": "Praktikum Sistem Basis Data",
"category": "Course",
"type": "event",
"date": "2026-12-15",
"start": "10:00",
"end": "12:00",
"important": true
},
{
"title": "Final Project PMPL",
"category": "Assignment",
"type": "deadline",
"date": "2026-12-17",
"start": "23:59",
"end": "23:59",
"important": true
}
]
```

## Rules for Classification, Ranking, and Conflict Checking

- **Allowed categories (R1, R5):** Assignment, Course, Spiritual, Institute, Faculty, Department, Personal (priority order: Assignment &gt; Course &gt; Spiritual &gt; Institute &gt; Faculty &gt; Department &gt; Personal).<br>
- **Urgency calculation (R3):** Calculated relative to current date and time (&lt;= 72 hours = Urgent, &gt; 72 hours = Not Urgent).<br>
- Activities whose start time has already passed are treated as `Urgent`.
- **Quadrant classification (R4):**<br>
  &nbsp;&nbsp;- Important + Urgent -&gt; DO<br>
  &nbsp;&nbsp;- Important + Not Urgent -&gt; DECIDE<br>
  &nbsp;&nbsp;- Not Important + Urgent -&gt; DELEGATE (if category == "Personal" and within 72 hours on a busy day—a date with at least 1 Important activity or 2+ activities—routed to DELETE)<br>
  &nbsp;&nbsp;- Not Important + Not Urgent -&gt; DELETE<br>
- **In-quadrant ranking (R5):** Chronological order (earliest date/time first), then category priority on ties.<br>
- **Conflict detection (R6):** Overlapping date and time ranges between activities on the same date.
## Code Structure

| Function | Job | Req |
| :--- | :--- | :--- |
| `load_activities()` | Load saved activities from `activities.json` when the app starts | R8 |
| `save_activities()` | Save activities to `activities.json` | R8 |
| `is_urgent()` | Check whether an activity is within 72 hours of the current date and time | R3 |
| `classify_quadrant()` | Classify an activity into `DO`, `DECIDE`, `DELEGATE`, or `DELETE` (including Personal busy-day rule) | R4 |
| `sort_activities()` | Rank activities chronologically first, then by category priority | R5 |
| `find_conflicts()` | Detect overlapping dates and time ranges and notify the user | R6 |
| `add_activity()` | Validate inputs, check conflicts, add an activity, and save to `activities.json` | R1, R6, R8 |
| `list_activities()` | Display all saved activities or show `"No activities found"` when empty | R2, R8 |
| `show_matrix()` | Group, rank, and display the Eisenhower Matrix or show `"No activities to rank. Add an activity first"` when empty | R3, R4, R5, R6 |
| `edit_activity()` | Validate activity number, update activity details, re-check conflicts, and save | R1, R6, R7, R8 |
| `delete_activity()` | Validate activity number, confirm `yes/no`, and remove the activity from `activities.json` | R7, R8 |

## CLI Behavior & Matrix Output Notes

- **Editing (`edit <n>`):** Shows current field values in brackets (`[value]`). Pressing `Enter` keeps the existing value. Invalid non-numeric input prints `Please enter a valid activity number`, and out-of-range numbers print `Activity not found`. Saving prints `Activity <n> updated`.
- **Deleting (`delete <n>`):** Displays the target activity details before asking `Are you sure you want to delete this activity? (yes/no): `. Confirming prints `Activity <n> deleted`; cancelling prints `Deletion cancelled.`.
- **Deadline & Time Conflicts:** Same-day activities conflict if event time ranges overlap or if either activity is a `deadline`.

Example `matrix` output:

```text
=== EISENHOWER MATRIX ===
+----------------------------------------------------------+----------------------------------------------------------+
| DO (Important + Urgent)                                  | DECIDE (Important + Not Urgent)                          |
+==========================================================+==========================================================+
| 1. [Course] Praktikum SBD (2026-12-16 10:00-12:00)       | (empty)                                                  |
| [CONFLICT]                                               |                                                          |
+----------------------------------------------------------+----------------------------------------------------------+
| DELEGATE (Not Imp + Urgent)                              | DELETE (Not Imp + Not Urgent / Busy Personal)            |
+==========================================================+==========================================================+
| (empty)                                                  | (empty)                                                  |
+----------------------------------------------------------+----------------------------------------------------------+