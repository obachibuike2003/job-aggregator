from pydantic import BaseModel
from datetime import datetime
from typing import Optional


class JobCreate(BaseModel):
    title: str
    company: str
    location: str = "Remote"
    salary: Optional[str] = None
    description: Optional[str] = None
    url: str
    source: str
    tags: Optional[str] = None
    posted_at: Optional[datetime] = None


class Job(JobCreate):
    id: int
    scraped_at: datetime

    model_config = {"from_attributes": True}


class StatsResponse(BaseModel):
    total_jobs: int
    sources: dict[str, int]
