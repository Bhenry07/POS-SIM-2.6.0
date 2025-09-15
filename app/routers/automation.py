from fastapi import APIRouter, HTTPException
from app.models.automation import Schedule, AutomationTask
from typing import List

router = APIRouter(prefix="/api/automation", tags=["automation"])

# In-memory store for demo (replace with DB or file persistence)
schedules: List[Schedule] = []
tasks: List[AutomationTask] = []

@router.get("/schedules", response_model=List[Schedule])
def list_schedules():
    return schedules

@router.post("/schedules", response_model=Schedule)
def add_schedule(schedule: Schedule):
    schedules.append(schedule)
    return schedule

@router.get("/tasks", response_model=List[AutomationTask])
def list_tasks():
    return tasks

@router.post("/tasks", response_model=AutomationTask)
def add_task(task: AutomationTask):
    tasks.append(task)
    return task
