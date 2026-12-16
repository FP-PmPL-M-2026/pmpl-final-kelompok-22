# Matrixcal

Matrixcal is a command-line activity prioritization tool for university students built with Python. It organizes academic, organizational, and personal schedules into an Eisenhower Matrix (DO, DECIDE, DELEGATE, DELETE) using a 72-hour urgency rule, category priority ranking, schedule conflict detection, and local JSON persistence.

## Key Features
- Activity Management (add, list, edit <n>, delete <n>): Add event or deadline items (deadline defaults to 23:59), inspect numbered activities, edit fields while keeping existing values on Enter, and delete activities with yes/no confirmation.
- 72-Hour Urgency & Eisenhower Quadrants (matrix): Classifies items into DO, DECIDE, DELEGATE, and DELETE based on importance and urgency (<= 72 hours or past).
- Busy-Day Filtering for Personal Tasks: On days with at least one Important activity or at least two total activities, Not Important + Urgent Personal activities are classified under DELETE.
- Chronological & Category Sorting: Orders activities by date, start, end, category priority rank, and title (Assignment > Course > Spiritual > Institute > Faculty > Department > Personal).
- Schedule Conflict Detection ([CONFLICT]): Detects overlapping events or same-date deadlines and prints conflict warnings when adding or editing activities.
- Local JSON Persistence: Loads saved activities on startup and persists changes to activities.json.

## Project Structure

```text
.
├── docs/
│   ├── 03_use_case/
│   │   ├── use_case_diagram.png
│   │   └── use_cases.md
│   ├── 01_plan.md
│   ├── 02_requirements.md
│   ├── 04_design.md
│   └── 05_testing.md
├── src/
│   └── matrixcal.py
├── activities.json
└── README.md
```

## Requirements & Setup
- Python 3.10+ (tested on Python 3.15.3; uses Python standard library modules only).

Run from the project root:

python src/matrixcal.py

## CLI Commands
- add: Add a new event or deadline (deadline sets time to 23:59) and save to activities.json
- list: List all saved activities with index numbers, category, date/time, and importance
- matrix: Show the 2x2 Eisenhower Matrix with wrapped lines and [CONFLICT] indicators
- edit <n>: Edit activity <n>, re-check conflicts, and update activities.json
- delete <n>: Display activity <n> details and remove it after yes/no confirmation
- exit: Save activities to activities.json and exit the application

## Categories (Priority Order)
1. Assignment
2. Course
3. Spiritual
4. Institute
5. Faculty
6. Department
7. Personal

## Team
- Kathleen Widjaja - 5053261015
- Aqila Irdina Yudi - 5053261029