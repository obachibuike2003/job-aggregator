from sqlalchemy.orm import Session
from sqlalchemy import or_, func
from app import models, schemas
from typing import List, Optional


def get_jobs(
    db: Session,
    skip: int = 0,
    limit: int = 20,
    keyword: Optional[str] = None,
    company: Optional[str] = None,
    location: Optional[str] = None,
    source: Optional[str] = None,
) -> List[models.Job]:
    query = db.query(models.Job)
    if keyword:
        query = query.filter(
            or_(
                models.Job.title.ilike(f"%{keyword}%"),
                models.Job.description.ilike(f"%{keyword}%"),
                models.Job.tags.ilike(f"%{keyword}%"),
            )
        )
    if company:
        query = query.filter(models.Job.company.ilike(f"%{company}%"))
    if location:
        query = query.filter(models.Job.location.ilike(f"%{location}%"))
    if source:
        query = query.filter(models.Job.source == source)
    return query.order_by(models.Job.scraped_at.desc()).offset(skip).limit(limit).all()


def get_job(db: Session, job_id: int) -> Optional[models.Job]:
    return db.query(models.Job).filter(models.Job.id == job_id).first()


def upsert_jobs(db: Session, jobs: List[schemas.JobCreate]) -> int:
    new_count = 0
    for job in jobs:
        exists = db.query(models.Job).filter(models.Job.url == job.url).first()
        if not exists:
            db.add(models.Job(**job.model_dump()))
            new_count += 1
    db.commit()
    return new_count


def count_jobs(db: Session) -> int:
    return db.query(models.Job).count()


def count_by_source(db: Session) -> dict:
    rows = db.query(models.Job.source, func.count(models.Job.id)).group_by(models.Job.source).all()
    return {source: count for source, count in rows}
