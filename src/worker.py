from celery import Celery
from src.core.config import settings

app = Celery("lead_gen", broker=settings.REDIS_URL, backend=settings.REDIS_URL)
app.conf.task_serializer = "json"


@app.task(name="run_pipeline")
def run_pipeline_task() -> None:
    import asyncio
    from src.pipeline import run_pipeline
    asyncio.run(run_pipeline())
