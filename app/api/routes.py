from fastapi import APIRouter, Depends, HTTPException, BackgroundTasks
from sqlalchemy.orm import Session
from typing import List, Optional
from app.database import get_db
from app import crud, schemas
from app.scrapers.scheduler import run_all_scrapers

router = APIRouter()


@router.get("/jobs", response_model=List[schemas.Job], summary="List and search jobs")
def list_jobs(
    keyword: Optional[str] = None,
    company: Optional[str] = None,
    location: Optional[str] = None,
    source: Optional[str] = None,
    skip: int = 0,
    limit: int = 20,
    db: Session = Depends(get_db),
):
    return crud.get_jobs(
        db, skip=skip, limit=limit,
        keyword=keyword, company=company,
        location=location, source=source,
    )


@router.get("/jobs/{job_id}", response_model=schemas.Job, summary="Get a single job by ID")
def get_job(job_id: int, db: Session = Depends(get_db)):
    job = crud.get_job(db, job_id)
    if not job:
        raise HTTPException(status_code=404, detail="Job not found")
    return job


@router.post("/scrape", status_code=202, summary="Trigger a manual scrape")
def trigger_scrape(background_tasks: BackgroundTasks):
    background_tasks.add_task(run_all_scrapers)
    return {"message": "Scraping started in background"}


@router.get("/stats", response_model=schemas.StatsResponse, summary="Job count by source")
def get_stats(db: Session = Depends(get_db)):
    return schemas.StatsResponse(
        total_jobs=crud.count_jobs(db),
        sources=crud.count_by_source(db),
    )
