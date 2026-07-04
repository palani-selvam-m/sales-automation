"""arq WorkerSettings — registers the pipeline jobs and Redis connection."""
from __future__ import annotations

from app.core.logging import configure_logging
from app.infrastructure.workers.jobs import (
    analyze_campaign,
    export_to_excel,
    fetch_apollo_leads,
    fetch_websearch_leads,
    rule_prefilter,
)
from app.infrastructure.workers.queue import redis_settings


async def on_startup(ctx: dict) -> None:
    configure_logging()


class WorkerSettings:
    functions = [
        fetch_apollo_leads,
        fetch_websearch_leads,
        rule_prefilter,
        analyze_campaign,
        export_to_excel,
    ]
    redis_settings = redis_settings()
    on_startup = on_startup
    max_jobs = 10
    job_timeout = 1800  # 30 min — analysis fan-out can be long
    keep_result = 3600
