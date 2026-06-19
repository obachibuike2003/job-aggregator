from apscheduler.schedulers.background import BackgroundScheduler
from apscheduler.triggers.interval import IntervalTrigger
from app.database import SessionLocal
from app.crud import upsert_jobs
from app.scrapers.remoteok import RemoteOKScraper
from app.scrapers.weworkremotely import WeWorkRemotelyScraper
from app.scrapers.himalayas import HimalayasScraper
from app.config import settings


def run_all_scrapers():
    db = SessionLocal()
    scrapers = [
        RemoteOKScraper(),
        WeWorkRemotelyScraper(),
        HimalayasScraper(),
    ]
    total_new = 0
    try:
        for scraper in scrapers:
            jobs = scraper.run()
            if jobs:
                new = upsert_jobs(db, jobs)
                print(f"[{scraper.source_name}] {new} new jobs saved (scraped {len(jobs)})")
                total_new += new
    finally:
        db.close()
    print(f"Scrape complete — {total_new} new jobs added")


def start_scheduler() -> BackgroundScheduler:
    scheduler = BackgroundScheduler()
    scheduler.add_job(
        run_all_scrapers,
        trigger=IntervalTrigger(hours=settings.SCRAPE_INTERVAL_HOURS),
        id="job_scraper",
        replace_existing=True,
    )
    scheduler.start()
    print(f"Scheduler started — scraping every {settings.SCRAPE_INTERVAL_HOURS}h")
    return scheduler
