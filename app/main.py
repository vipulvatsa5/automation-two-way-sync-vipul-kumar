from fastapi import FastAPI
from sqlalchemy.orm import Session
from .db import Base, engine, SessionLocal
from .models import Task

Base.metadata.create_all(bind=engine)

app = FastAPI(title="Work Tracker API")


@app.get("/")
def root():
    return {"message": "Work Tracker API running"}


@app.get("/health")
def health():
    return {"status": "ok"}


@app.post("/task")
def upsert_task(task: dict):
    db: Session = SessionLocal()
    existing = db.query(Task).filter(Task.lead_id == task["lead_id"]).first()

    if not existing:
        # Create task
        new_task = Task(**task)
        db.add(new_task)
        db.commit()
        db.close()
        print(f"[CREATE] Task created for {task['lead_id']}")
        return {"message": "created"}

    # UPDATE RULE: Update DB ONLY IF STATUS is different
    if existing.status != task["status"]:
        print(f"[UPDATE] Updating task {task['lead_id']} from {existing.status} → {task['status']}")
        existing.status = task["status"]
        existing.notes = task.get("notes", existing.notes)
        db.commit()
        db.close()
        return {"message": "updated"}

    # No change
    print(f"[SKIP] Task for {task['lead_id']} unchanged.")
    db.close()
    return {"message": "no_change"}


    

@app.get("/tasks")
def fetch_tasks():
    db: Session = SessionLocal()
    tasks = db.query(Task).all()
    db.close()
    return [
        {
            "id": t.id,
            "title": t.title,
            "status": t.status,
            "lead_id": t.lead_id,
            "notes": t.notes,
        }
        for t in tasks
    ]


def get_all_tasks():
    db: Session = SessionLocal()
    tasks = db.query(Task).all()
    db.close()
    return [
        {
            "id": t.id,
            "lead_id": t.lead_id,
            "status": t.status,
            "notes": t.notes
        }
        for t in tasks
    ]
