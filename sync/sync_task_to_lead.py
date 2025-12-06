# sync/sync_task_to_lead.py

import logging
from integrations.sheets_client import get_row_by_id, update_cell_by_id
from app.main import get_all_tasks  # Your function to fetch tasks
from app.models import TASK_STATUS_TO_LEAD_STATUS

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(message)s"
)

def sync_task_to_lead():
    logging.info("Starting Task → Lead sync...")

    try:
        tasks = get_all_tasks()  # Fetch tasks from Work Tracker API
        logging.info(f"Fetched {len(tasks)} tasks from Work Tracker.")
    except Exception as e:
        logging.error(f"Failed to fetch tasks: {e}")
        return

    for task in tasks:
        lead_id = task.get("lead_id")
        if not lead_id:
            logging.warning(f"Task {task['id']} has no lead_id, skipping.")
            continue

        # Map task status → lead status
        task_status = task.get("status")
        lead_status = TASK_STATUS_TO_LEAD_STATUS.get(task_status)
        if not lead_status:
            logging.warning(f"Task {task['id']} has unrecognized status {task_status}, skipping.")
            continue

        try:
            # Fetch lead row by lead_id
            lead_row = get_row_by_id(lead_id)
            if not lead_row:
                logging.warning(f"No lead found for ID {lead_id}, skipping.")
                continue

            # Only update if status is different
            current_status = lead_row.get("status")
            if current_status == lead_status:
                logging.info(f"Lead {lead_id} already has status {lead_status}, skipping update.")
                continue

            # Update lead status in sheet
            update_cell_by_id(lead_id, {"status": lead_status})
            logging.info(f"Lead {lead_id} updated to status {lead_status} based on Task {task['id']}.")

        except Exception as e:
            logging.error(f"Failed to update lead {lead_id}: {e}")

    logging.info("Task → Lead sync complete.")


if __name__ == "__main__":
    sync_task_to_lead()
