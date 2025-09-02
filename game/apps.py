# game/apps.py
import os, asyncio, threading
from django.apps import AppConfig
from apscheduler.schedulers.asyncio import AsyncIOScheduler

_scheduler = None
_loop = None

class GameConfig(AppConfig):
    default_auto_field = 'django.db.models.BigAutoField'
    name = 'game'

    def ready(self):
        if os.environ.get("RUN_MAIN") != "true":
            return
        global _scheduler, _loop
        if _scheduler:  # уже запущен
            return

        _loop = asyncio.new_event_loop()
        threading.Thread(target=_loop.run_forever, daemon=True).start()

        _scheduler = AsyncIOScheduler(event_loop=_loop, timezone="UTC")

        # ленивые импорты, чтобы не тянуть модели до ready()
        from mysite.scheduler import register_async_jobs
        register_async_jobs(_scheduler)

        _scheduler.start()
