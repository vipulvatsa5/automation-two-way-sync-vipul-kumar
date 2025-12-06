# Automation Two-Way Sync – Vipul Kumar

## Overview

This project implements a **two-way sync** between a **Lead Tracker** in Google Sheets and a simple **Work Tracker** service built with FastAPI and SQLite.  
Leads in Google Sheets are converted into tasks in the Work Tracker, and task status changes are propagated back to the corresponding leads in the sheet.

- **Lead Tracker:** Google Sheets (free tier, Google Sheets API)  
- **Work Tracker:** Custom FastAPI service exposing a `/task` endpoint backed by SQLite (`tasks.db`)  

---

## Architecture & Flow

### Data Model

**Lead (Google Sheets – `Leads` sheet)**  
- `id` – unique string (column A)  
- `name` – lead name (column B)  
- `email` – lead email (column C)  
- `status` – `NEW | CONTACTED | QUALIFIED | LOST` (column D)  
- `source` – optional, e.g. LinkedIn, Website (column E)  

**Task (Work Tracker – SQLite `tasks` table)**  
- `id` – string primary key (generated as `task-{lead_id}`)  
- `title` – e.g. `Follow up: <lead name>`  
- `status` – `TODO | IN_PROGRESS | DONE | CANCELLED`  
- `lead_id` – unique reference to the lead  
- `notes` – optional (stores `source`)  

### Status Mapping

**Lead → Task**

| Lead status | Task status   |
|------------|---------------|
| `NEW`      | `TODO`        |
| `CONTACTED`| `IN_PROGRESS` |
| `QUALIFIED`| `DONE`        |
| `LOST`     | `DONE`        |

**Task → Lead**

| Task status   | Lead status |
|---------------|------------|
| `TODO`        | `CONTACTED`|
| `IN_PROGRESS` | `CONTACTED`|
| `DONE`        | `QUALIFIED`|
| `CANCELLED`   | `LOST`     |

### Sync Flow

- **Lead → Task (`sync/sync_lead_to_task.py`)**
  - Reads all leads from the `Leads` sheet using the Google Sheets API.
  - Skips leads with status `LOST`.
  - Builds a deterministic task payload:
    - `id = "task-" + lead.id`
    - `title = "Follow up: " + lead.name`
    - `status` mapped using `STATUS_MAP`.
  - Sends `POST http://localhost:8000/task` with the task JSON.
  - The FastAPI `/task` endpoint **upserts by `lead_id`**:
    - If a task exists: updates `status` and `notes`.
    - Else: creates a new task row.
  - Running the sync multiple times does **not** create duplicates.

- **Task → Lead (`sync/sync_task_to_lead.py`)**
  - Fetches tasks via `get_all_tasks()` from `app.main` (currently a stub).
  - Maps task status to lead status using `TASK_STATUS_TO_LEAD_STATUS`.
  - For each task with a `lead_id`:
    - Looks up the lead in the sheet (`get_row_by_id`).
    - Updates the `status` cell only if the status actually changed (`update_cell_by_id`).
  - Uses logging to record info, warnings, and errors.

### Architecture Diagram (ASCII)

+------------------+ +-------------------------+ +----------------------+
| Google Sheets | HTTP | FastAPI Work Tracker | SQLite | tasks.db |
| (Leads sheet) | <------> | /task endpoint | <------> | Tasks table |
+------------------+ +-------------------------+ +----------------------+
^ ^
| |
| |
| |
sync_task_to_lead.py sync_lead_to_task.py
(Task → Lead) (Lead → Task)



---

## Project Structure

automation-two-way-sync-raghu/
│
├── app/                  # FastAPI app (Work Tracker)
│   ├── main.py
│   ├── db.py
│   ├── models.py
│   └── routes.py
│
├── integrations/         # External APIs
│   └── sheets_client.py
│
├── sync/                 # Sync logic
│   ├── sync_lead_to_task.py
│   └── sync_task_to_lead.py
│
├── scripts/
│   └── run_sync.py       # Runner
│
├── requirements.txt
├── .env.example
├── README.md

---


---

## Setup Instructions

### 1. Prerequisites

- Python **3.10+**  
- A Google Cloud project with:
  - **Google Sheets API** enabled  
  - **Service Account** created  
- A Google Sheet with a worksheet named **`Leads`** and headers in row 1  

### 2. Google Sheets & Credentials

1. Create a **Service Account** in Google Cloud Console.  
2. Enable the **Google Sheets API**.  
3. Download the JSON key and save it as `credentials.json` in the project root (or another path).  
4. Share your Google Sheet with the **service account email** (Editor access).  
5. Copy the **Spreadsheet ID** from the sheet URL.

### 3. Environment Variables

Create a `.env` file based on `.env.example`:

GOOGLE_APPLICATION_CREDENTIALS=./credentials.json
SPREADSHEET_ID=<your-spreadsheet-id>


> **Note:** Do **not** commit `.env` or the real `credentials.json` to Git.

### 4. Install Dependencies

pip install -r requirements.txt

### 5. Run FastAPI Service

Start the Work Tracker API:

uvicorn app.main:app --reload


- Health check: open `http://localhost:8000/health`  
  - Expected response: `{"status": "ok"}`

---

## Usage

### Run Both Sync Directions

Use the helper script:

python -m scripts.run_sync


This will:

1. **Lead → Task**
   - Read all leads from Google Sheets.
   - Upsert tasks via `POST /task`.
2. **Task → Lead**
   - Read tasks from `get_all_tasks()` (currently stubbed).
   - Update lead statuses in the sheet.

You can also run them individually:

python -c "from sync.sync_lead_to_task import sync_leads; sync_leads()"
python -c "from sync.sync_task_to_lead import sync_task_to_lead; sync_task_to_lead()"


### Demo Scenarios

#### Lead → Task Demo

1. Add or edit rows in the `Leads` sheet (change `status`, add a new `id`, etc.).  

2. Run: python -m scripts.run_sync

3. Inspect `tasks.db` (e.g. using `sqlite3 tasks.db` or a DB browser) to see new/updated tasks.

#### Task → Lead Demo

1. Update `get_all_tasks()` in `app.main` to return realistic tasks that reference your actual `lead_id`s, or connect it to a real work tracker API.  
2. Run: python -m scripts.run_sync



3. Check the `status` column in the `Leads` sheet to see which leads were updated.

---

## Error Handling & Idempotency

### Idempotency & Deduplication

- Every task ID is **deterministic**: `task-{lead_id}`.  
- `lead_id` is unique in the `tasks` table.  
- The `/task` endpoint:
- Queries by `lead_id`.  
- **Updates** existing tasks or **inserts** a new one.  
- Re-running the sync multiple times does **not** create duplicate tasks.

### Error Handling & Logging

- `sync_task_to_lead.py` uses the standard `logging` module:
- Logs when:
 - A task has no `lead_id`.  
 - A task has an unknown status.  
 - A lead ID in a task does not exist in the sheet.  
 - Updating a lead fails.  
- Google Sheets operations are wrapped in helper functions, so a single bad record does not crash the whole sync.  
- `requests.post` to `/task` can be easily extended with timeouts and retry/backoff if needed.

---

## Assumptions & Limitations

- Work Tracker is a **local FastAPI service**, not a hosted SaaS, but still uses real HTTP and a database.  
- `get_all_tasks()` is currently a **stub** returning hard-coded data; in production it should call a real API or query the database directly.  
- Only the **status** field is synced from tasks back to leads (no reverse sync for name/email).  
- No authentication is implemented for `/task`; in a real system, API keys or auth middleware would be added.  
- Sync is triggered manually by running scripts (no cron or background scheduler yet).

---

### Verification

- All AI-generated snippets were **reviewed, adapted, and tested** locally.  
- No secrets or private keys were shared with AI tools.  
- Environment configuration and credentials are handled only via local `.env` and `credentials.json`.


---