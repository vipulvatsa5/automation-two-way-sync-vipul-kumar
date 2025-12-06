from sqlalchemy import Column, String
from .db import Base

class Task(Base):
    __tablename__ = "tasks"

    id = Column(String, primary_key=True, index=True)
    title = Column(String)
    status = Column(String)
    lead_id = Column(String, unique=True, index=True)
    notes = Column(String)
    
TASK_STATUS_TO_LEAD_STATUS = {
    "TODO": "CONTACTED",
    "IN_PROGRESS": "CONTACTED",
    "DONE": "QUALIFIED",
    "CANCELLED": "LOST"
}
