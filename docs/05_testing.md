# Matrixcal — Testing Documentation (`05_testing.md`)

This document summarizes the test plan and execution results for functional behavior, classification rules, data persistence, and invalid input handling in the **Matrixcal** CLI application (`src/matrixcal.py`).

## 1. Scope & Test Environment
- **Target Application:** `src/matrixcal.py` (Python CLI)
- **Storage File:** `activities.json`
- **Requirements & Use Case References:** `R1`–`R8` and `UC1`–`UC5`
- **Primary Test Data:**
  1. `Praktikum Sistem Basis Data` | `Course` | `event` | `2026-12-16` | `10:00-12:00` | `Important: y`
  2. `Rapat UKM Esports ITS` | `Institute` | `event` | `2026-12-16` | `11:00-12:30` | `Important: n`
  3. `Evening Walk & Lulur` | `Personal` | `event` | `2026-12-16` | `18:00-19:00` | `Important: n`
  4. `Submit FP Draft` | `Assignment` | `deadline` | `2026-12-17` | `23:59-23:59` | `Important: y`
  5. `Evaluasi Program Fakultas` | `Faculty` | `event` | `2026-12-22` | `09:00-11:00` | `Important: y`
  6. `Arsip Dokumen Himpunan` | `Department` | `deadline` | `2026-12-23` | `23:59-23:59` | `Important: n`

## 2. Test Cases

| Test ID | Req / UC | Test Scenario / Input | Expected Result | Status | Notes / Evidence |
| :--- | :--- | :--- | :--- | :--- | :--- |
| `TC-01` | `R8`, `UC2` | Run the app when `activities.json` does not exist or is empty `[]`, then type `list` | App runs without error; `list` prints `No activities found` | PASS | When `activities.json` is missing or empty `[]`, `list` runs without error and prints `No activities found`. |
| `TC-02` | `R3`–`R6`, `UC3` | Run `matrix` when the activity list is empty | Prints `No activities to rank. Add an activity first` | PASS | When the activity list is empty, `matrix` prints `No activities to rank. Add an activity first`. |
| `TC-03` | `R1`, `R8`, `UC1` | Type `add` and enter a valid event (`Praktikum Sistem Basis Data`, `Course`, `event`, `2026-12-16`, `10:00`, `12:00`, `y`) | Activity is added, saved to `activities.json`, and a confirmation message is printed | PASS | `Praktikum Sistem Basis Data` (`2026-12-16`, `10:00-12:00`, `Important: y`) was added, confirmed, and saved to `activities.json`. |
| `TC-04` | `R1`, `R8`, `UC1` | Type `add` for a `deadline` (`Submit FP Draft`, `Assignment`, `deadline`, `2026-12-17`, `y`) | Time automatically defaults to `23:59` and is saved to `activities.json` | PASS | `Submit FP Draft` with type `deadline` (`2026-12-17`, `Important: y`) was automatically set to `23:59` and saved to `activities.json`. |
| `TC-05` | `R1`, `R6`, `UC1` | Type `add` for `Rapat UKM Esports ITS` (`2026-12-16`, `11:00-12:30`, `n`) while `Praktikum Sistem Basis Data` (`10:00-12:00`) already exists | Activity is saved and a `[CONFLICT]` warning is printed for `2026-12-16` | PASS | Adding `Rapat UKM Esports ITS` (`2026-12-16`, `11:00-12:30`) printed a `[CONFLICT]` warning due to overlap with `Praktikum Sistem Basis Data` on the same date. |
| `TC-06` | `R3`, `UC3` | Check urgency for activities `<= 72 hours` (or past) vs `> 72 hours` when running `matrix` | Items `<= 72 hours` are `Urgent`; items `> 72 hours` (such as `2026-12-22` and `2026-12-23`) are `Not Urgent` | PASS | In the `matrix` output (tested Dec 16, 2026), items within 72 hours were marked `Urgent`, while `Evaluasi Program Fakultas` (`2026-12-22`) and `Arsip Dokumen Himpunan` (`2026-12-23`) were `Not Urgent` (`DECIDE` & `DELETE`). |
| `TC-07` | `R4`, `UC3` | Check quadrant classification for `DO`, `DECIDE`, `DELEGATE`, and `DELETE` | `Imp+Urg` -> `DO`, `Imp+NotUrg` -> `DECIDE`, `NotImp+NotUrg` -> `DELETE`, and `Personal` on a busy day (`2026-12-16`) -> `DELETE` | PASS | The `matrix` output classified all activities according to quadrant rules (`DO`, `DECIDE`, `DELEGATE`, `DELETE`), routing `Evening Walk & Lulur` (`Personal`) to `DELETE` due to a busy day on `2026-12-16`. |
| `TC-08` | `R5`, `UC3` | Check item ordering within the same quadrant | Ordered chronologically (`date`, `start`, `end`), with category priority tie-breaker (`Assignment` > `Course` > `Spiritual` > `Institute` > `Faculty` > `Department` > `Personal`) | PASS | Items within each quadrant appeared in chronological order (`date`, `start`, `end`) and followed category priority (`Assignment` > `Course` > ... > `Personal`). |
| `TC-09` | `R2`, `UC2` | Type `list` after adding multiple activities | All activities are listed numbered from `1` with category, title, date, time/deadline, and importance status | PASS | The `list` command printed all saved activities numbered starting from `1` with category, title, date, time/deadline, and importance status. |
| `TC-10` | `R1`, `R6`, `R7`, `R8`, `UC4` | Type `edit <n>`, press `Enter` on unchanged fields, and update time/importance | Data is updated in `activities.json`, conflicts are re-checked, and `Activity <n> updated` is printed | PASS | Running `edit 2` kept existing values when `Enter` was pressed, updated item 2's time/importance in `activities.json`, re-checked conflicts, and printed `Activity 2 updated`. |
| `TC-11` | `R7`, `R8`, `UC5` | Type `delete <n>`, then answer `no` at the confirmation prompt | Item details are shown, deletion is cancelled (`Deletion cancelled.`), and `activities.json` remains unchanged | PASS | Running `delete 2` displayed the item details and cancelled deletion when `no` was entered (`Deletion cancelled.`), leaving `activities.json` intact. |
| `TC-12` | `R7`, `R8`, `UC5` | Type `delete <n>`, then answer `yes` at the confirmation prompt | Item is removed from the list and `activities.json` is updated, printing `Activity <n> deleted` | PASS | Running `delete <n>` with `yes` confirmation removed the item from the list and `activities.json`, and printed `Activity <n> deleted`. |
| `TC-13` | `R8` | Type `exit` (or close the terminal), then reopen the app and run `list` | All latest saved data is automatically loaded from `activities.json` | PASS | After exiting with `exit` and restarting the application, `list` still displayed all latest saved data from `activities.json`. |
| `TC-14` | `R1`, `R7`, `UC1`, `UC4`, `UC5` | Test invalid inputs: empty title, invalid category/type/date/time, `end <= start`, non-numeric or out-of-range index for `edit`/`delete`, and `delete` confirmation other than `yes`/`no` | App rejects invalid inputs with clear validation messages and does not crash | PASS | Invalid inputs on `add` (empty title, invalid category/type/date/time, `end <= start`, importance not `y`/`n`), `edit`/`delete` (non-numeric or out-of-range index), and `delete` confirmation other than `yes`/`no` were rejected with clear validation messages without crashing. |

## 3. Test Summary
- **Total Test Cases:** 14 (`TC-01` to `TC-14`)
- **Passed:** 14
- **Failed / Needs Fix:** 0