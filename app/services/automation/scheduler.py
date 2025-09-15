from apscheduler.schedulers.background import BackgroundScheduler
from apscheduler.triggers.cron import CronTrigger
from typing import Callable, Dict
import threading

class AutomationScheduler:
    def __init__(self):
        self.scheduler = BackgroundScheduler()
        self.lock = threading.Lock()
        self.jobs: Dict[str, str] = {}  # task_id -> job_id

    def start(self):
        self.scheduler.start()

    def shutdown(self):
        self.scheduler.shutdown()

    def add_cron_job(self, task_id: str, func: Callable, cron_kwargs: dict):
        with self.lock:
            job = self.scheduler.add_job(func, CronTrigger(**cron_kwargs), id=task_id, replace_existing=True)
            self.jobs[task_id] = job.id

    def remove_job(self, task_id: str):
        with self.lock:
            if task_id in self.jobs:
                self.scheduler.remove_job(self.jobs[task_id])
                del self.jobs[task_id]

scheduler = AutomationScheduler()
