from apscheduler.schedulers.asyncio import AsyncIOScheduler
from apscheduler.triggers.cron import CronTrigger
from agenda_manager import update_pinned_message, unpin_old_message, rollover_agenda

def setup_scheduler(app):
    scheduler = AsyncIOScheduler(timezone="Europe/Moscow")
    scheduler.add_job(rollover_agenda, CronTrigger(hour=0, minute=0))
    scheduler.add_job(update_pinned_message, CronTrigger(hour=12, minute=0, day_of_week="mon-fri"))
    scheduler.add_job(unpin_old_message, CronTrigger(hour=13, minute=0, day_of_week="mon-fri"))
    scheduler.start()
    app.job_queue.scheduler = scheduler