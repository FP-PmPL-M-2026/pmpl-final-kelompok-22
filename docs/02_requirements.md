# Requirements: Matrixcal

## What the App Must Do

| ID | Requirement |
| --- | --- |
| R1 | User can add an activity with a category (`Spiritual`, `Faculty`, `Department`, `Assignment`, `Personal`, `Course`, `Institute`), activity name, date/time range or deadline, and importance status (`Important` or `Not Important`) |
| R2 | User can view a list of all saved activities |
| R3 | System calculates urgency relative to the current date and time (`Urgent` if within 72 hours; `Not Urgent` if more than 72 hours away) |
| R4 | System classifies activities into Eisenhower Matrix quadrants (`DO`, `DECIDE`, `DELEGATE`, `DELETE`) based on importance and urgency, routing `Personal` + `Not Important` activities within 72 hours to `DELETE` during busy days |
| R5 | System ranks activities within each quadrant chronologically by earliest date/time first, breaking same-time ties by category priority (`Assignment` > `Course` > `Spiritual` > `Institute` > `Faculty` > `Department` > `Personal`) |
| R6 | System detects schedule conflicts when two or more activities have overlapping dates and time ranges and notifies the user |
| R7 | User can edit or delete an existing activity by its number |
| R8 | Activities are saved to a local JSON file and loaded automatically when the app starts |