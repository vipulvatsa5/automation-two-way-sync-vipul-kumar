# sync/sync_lead_to_task.py
import requests
from integrations.sheets_client import get_leads

STATUS_MAP = {
    "NEW": "TODO",
    "CONTACTED": "IN_PROGRESS",
    "QUALIFIED": "DONE",
    "LOST": "DONE",
}

API_TASKS = "http://localhost:8000/tasks"
API_TASK_POST = "http://localhost:8000/task"

def sync_leads():
    leads = get_leads()  # list of dicts from sheet

    # Fetch current tasks once
    try:
        resp = requests.get(API_TASKS, timeout=5)
        resp.raise_for_status()
        tasks = resp.json()
    except Exception as e:
        print(f"[ERROR] Failed to fetch tasks from API: {e}")
        tasks = []

    # build lookup by task id
    tasks_by_id = {t["id"]: t for t in tasks}

    for lead in leads:
        lead_id = lead.get("id")
        if not lead_id:
            print("[WARN] Skipping lead with no id")
            continue

        if lead.get("status") == "LOST":
            print(f"[SKIP] Lead {lead_id} is LOST — skipping")
            continue

        task_id = f"task-{lead_id}"
        mapped_status = STATUS_MAP.get(lead["status"])
        if mapped_status is None:
            print(f"[WARN] Unknown lead status {lead['status']} for {lead_id}, skipping")
            continue

        db_task = tasks_by_id.get(task_id)

        payload = {
            "id": task_id,
            "title": f"Follow up: {lead.get('name','')}",
            "status": mapped_status,
            "lead_id": lead_id,
            "notes": lead.get("source", "")
        }

        if db_task is None:
            # create
            try:
                r = requests.post(API_TASK_POST, json=payload, timeout=5)
                print(f"[CREATE] {lead_id}: {r.text}")
            except Exception as e:
                print(f"[ERROR] Failed to create task for {lead_id}: {e}")
            continue

        # db_task exists — only update if different
        if db_task.get("status") != mapped_status:
            try:
                r = requests.post(API_TASK_POST, json=payload, timeout=5)
                print(f"[UPDATE] {lead_id}: {r.text}")
            except Exception as e:
                print(f"[ERROR] Failed to update task for {lead_id}: {e}")
        else:
            print(f"[SKIP] No change for {lead_id}")
