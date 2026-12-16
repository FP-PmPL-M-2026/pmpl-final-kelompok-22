# Use Cases: Matrixcal

![Use case diagram](use_case_diagram.png)

## UC1: Add Activity
- **Actor:** User (ITS Student)
- **Requirement:** R1, R6, R8
- **Main steps:**
  1. User types `add` command to add an activity.
  2. User enters the activity name, category (`Spiritual`, `Faculty`, `Department`, `Assignment`, `Personal`, `Course`, `Institute`), date/time range or deadline, and importance (`Important` or `Not Important`).
  3. System checks if the activity overlaps with any existing schedule on the same date and time range, printing a conflict warning if detected.
  4. System saves the new activity to `activities.json` and prints a confirmation message.
- **Wrong input:**
  - Empty activity name: app prints `"Activity name cannot be empty"`.
  - Invalid category or importance value: app prints `"Invalid category/importance. Please choose from the valid options"`.
  - Invalid date/time format or end time earlier than start time: app prints `"Invalid date or time range"`.

## UC2: View All Activities
- **Actor:** User (ITS Student)
- **Requirement:** R2, R8
- **Main steps:**
  1. User types `list` to view all activities.
  2. System loads saved entries from `activities.json` and prints each activity with its number, category, name, date/deadline, and importance status.
- **Wrong input:**
  - No activities saved yet: app prints `"No activities found"`.

## UC3: View Eisenhower Matrix & Prioritized Ranking
- **Actor:** User (ITS Student)
- **Requirement:** R3, R4, R5, R6
- **Main steps:**
  1. User types `matrix` to generate/view the Eisenhower Matrix.
  2. System calculates each activity's urgency relative to the current date and time (`<= 72 hours` = Urgent; `> 72 hours` = Not Urgent).
  3. System classifies activities into `DO`, `DECIDE`, `DELEGATE`, and `DELETE` (routing `Personal` + `Not Important` items within 72 hours to `DELETE` on busy days).
  4. System ranks items inside each quadrant chronologically first, then by category priority (`Assignment` > `Course` > `Spiritual` > `Institute` > `Faculty` > `Department` > `Personal`), and highlights any time conflicts.
- **Wrong input:**
  - No activities saved yet: app prints `"No activities to rank. Add an activity first"`.

## UC4: Edit Activity
- **Actor:** User (ITS Student)
- **Requirement:** R1, R6, R7, R8
- **Main steps:**
  1. User types `edit` followed by the activity number at the CLI prompt (e.g., `edit 1`) and presses Enter.
  2. System prints the current details and prompts for updated fields (name, category, date/time, or importance).
  3. System checks for schedule conflicts, updates `activities.json`, and prints `"Activity <n> updated"`.
- **Wrong input:**
  - Input is not a number: app prints `"Please enter a valid activity number"`.
  - Number out of range: app prints `"Activity not found"`.
  - Invalid updated date/time or category: app prints `"Invalid input, changes not saved"`.

## UC5: Delete Activity
- **Actor:** User (ITS Student)
- **Requirement:** R7, R8
- **Main steps:**
  1. User types `delete` followed by the activity number at the CLI prompt (e.g., `delete 1`) and presses Enter.
  2. System prints the matching activity details and prompts `"Are you sure you want to delete this activity? (yes/no)"`.
  3. User types `yes` and presses Enter.
  4. System removes the activity, updates `activities.json`, and prints `"Activity <n> deleted"`.
- **Alternative / Wrong input:**
  - User types `no`: CLI cancels deletion, keeps `activities.json` unchanged, and prints `"Deletion cancelled"`.
  - Confirmation input is neither `yes` nor `no`: CLI prints `"Please type 'yes' or 'no'"` and re-prompts.
  - Activity number is not a valid integer: CLI prints `"Please enter a valid activity number"`.
  - Activity number is out of range: CLI prints `"Activity not found"`.