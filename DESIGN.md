# Phase 1 - Task Management Design & Planning

## 1. Problem
People lose track of what is due, what is overdue, and how they actually spend time. The system records
tasks, keeps them in a file, and turns the history into productivity metrics and charts so the user can
see *where* work is completed or stalls.

## 2. Task flow
```
 add -> Pending -> (update) In Progress -> complete (date + actual minutes) -> Completed
          |                                         |
          +--- delete                               +--- reopen (status change clears completed date)
 every change -> validated -> auto-saved to CSV -> available to Pandas analysis -> report + charts
```

## 3. Data fields (one CSV row per task)
| Field | Type / rule | Why |
|---|---|---|
| id | int, unique, auto-increment | stable reference |
| title | text, 1-100 chars, required | what to do |
| description | text, <=300 chars | detail |
| category | Work, Study, Personal, Health, Finance, Other | category analysis |
| priority | High, Medium, Low | urgency analysis |
| status | Pending, In Progress, Completed | progress |
| created_date / due_date / completed_date | YYYY-MM-DD (real calendar dates) | lead time, on-time rate, trends |
| estimated_minutes / actual_minutes | int 1-1440 | estimation accuracy, time spent |

## 4. Category logic
Fixed list of six categories (case-insensitive input, stored in canonical form) so grouping in Pandas is
never fragmented by typos. "Other" is the default.

## 5. Priority rules
- User may pick High / Medium / Low.
- If left blank, priority is **suggested from the due date**: due in <=1 day -> High, <=3 days -> Medium,
  later or no date -> Low.
- A task not Completed whose due date is before today is flagged **OVERDUE**.

## 6. Storage method
CSV (`data/tasks.csv`): human-readable, opens in Excel, loads directly into Pandas. Writes are **atomic**
(temp file + replace) so a crash cannot corrupt data; corrupted/duplicate rows are skipped with a warning.
JSON export is also provided.

## 7. Architecture
`cli` -> `manager` (business rules) -> `validation` + `storage`; `analysis` reads the CSV with Pandas;
`visualization` draws charts from the analysis tables. Each module has one responsibility.

## 8. Expected output format
- Tables in the terminal (ID, title, category, priority, status, due, OVERDUE flag).
- Text summary: totals, completion %, on-time %, overdue, avg days to complete, time logged, productivity score.
- Five PNG charts and six plain-English insights.

### Productivity score (0-100)
`0.5 x completion rate + 0.3 x on-time rate + 0.2 x (100 - overdue share)` - rewards finishing, finishing
on time, and not letting open tasks go overdue.
