from apscheduler.schedulers.background import BackgroundScheduler
from apscheduler.triggers.cron import CronTrigger
from typing import Callable, Dict, List
import threading

class AutomationScheduler:
    def add_interval_job(self, task_id: str, func: Callable, minutes: int, start_date=None, end_date=None):
        from apscheduler.triggers.interval import IntervalTrigger
        with self.lock:
            trigger = IntervalTrigger(minutes=minutes, start_date=start_date, end_date=end_date)
            job = self.scheduler.add_job(func, trigger, id=task_id, replace_existing=True)
            self.jobs[task_id] = job.id
    def __init__(self):
        # Configure scheduler to prevent midnight blocking
        # misfire_grace_time=None: Don't try to catch up on missed jobs at all
        # coalesce=True: Combine multiple missed runs into one  
        # max_instances=1: Only one instance of each job at a time
        from apscheduler.executors.pool import ThreadPoolExecutor
        import logging
        
        # Enable APScheduler logging to diagnose midnight issues
        logging.getLogger('apscheduler').setLevel(logging.WARNING)
        
        self.scheduler = BackgroundScheduler(
            executors={
                'default': ThreadPoolExecutor(max_workers=3)  # Limit concurrent jobs
            },
            job_defaults={
                'misfire_grace_time': None,  # Don't catch up on missed jobs
                'coalesce': True,
                'max_instances': 1
            }
        )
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

    def get_job_status(self) -> List[Dict]:
        """Get status of all scheduled jobs"""
        with self.lock:
            job_statuses = []
            for task_id, job_id in self.jobs.items():
                try:
                    job = self.scheduler.get_job(job_id)
                    if job:
                        job_statuses.append({
                            'task_id': task_id,
                            'job_id': job_id,
                            'next_run_time': job.next_run_time.isoformat() if job.next_run_time else None,
                            'trigger': str(job.trigger),
                            'func_name': job.func.__name__ if hasattr(job.func, '__name__') else 'unknown'
                        })
                except Exception as e:
                    job_statuses.append({
                        'task_id': task_id,
                        'job_id': job_id,
                        'error': str(e),
                        'next_run_time': None,
                        'trigger': 'error',
                        'func_name': 'error'
                    })
            return job_statuses

scheduler = AutomationScheduler()
