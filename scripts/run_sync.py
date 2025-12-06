# from sync.sync_lead_to_task import sync_leads
# from sync.sync_task_to_lead import sync_task_to_lead

# # Sync Lead → Task
# sync_leads()
# print("Lead → Task sync complete")

# # Sync Task → Lead
# sync_task_to_lead()
# print("Task → Lead sync complete")

# print("All syncs completed successfully ✅")

# scripts/run_sync.py

# from sync.sync_lead_to_task import sync_leads
# from sync.sync_task_to_lead import sync_task_to_lead

# def main():
#     # Sync Lead -> Task
#     sync_leads()
#     print("Lead → Task sync complete")

#     # Sync Task -> Lead
#     sync_task_to_lead()
#     print("Task → Lead sync complete")

#     print("All syncs completed successfully ✅")

# if __name__ == "__main__":
#     main()

# scripts/run_sync.py

# DISABLE Lead -> Task sync
# from sync.sync_lead_to_task import sync_leads

# scripts/run_sync.py
import sys
from sync.sync_lead_to_task import sync_leads
from sync.sync_task_to_lead import sync_task_to_lead

USAGE = "Usage: python -m scripts.run_sync [lead-to-task|task-to-lead|both]\nDefault: both"

def main():
    mode = "both"
    if len(sys.argv) > 1:
        mode = sys.argv[1].lower()

    if mode not in ("lead-to-task", "task-to-lead", "both"):
        print(USAGE)
        return

    if mode in ("lead-to-task", "both"):
        print("Running Lead → Task sync...")
        sync_leads()

    if mode in ("task-to-lead", "both"):
        print("Running Task → Lead sync...")
        sync_task_to_lead()

    print("Done.")

if __name__ == "__main__":
    main()



