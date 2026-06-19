from sqlalchemy import Column, Integer, String, DateTime, Text, UniqueConstraint
from sqlalchemy.sql import func
from app.database import Base


class Job(Base):
    __tablename__ = "jobs"

    id = Column(Integer, primary_key=True, index=True)
    title = Column(String(255), nullable=False)
    company = Column(String(255), nullable=False)
    location = Column(String(255), default="Remote")
    salary = Column(String(255), nullable=True)
    description = Column(Text, nullable=True)
    url = Column(String(512), unique=True, nullable=False)
    source = Column(String(100), nullable=False)
    tags = Column(String(500), nullable=True)
    posted_at = Column(DateTime(timezone=True), nullable=True)
    scraped_at = Column(DateTime(timezone=True), server_default=func.now())

    __table_args__ = (UniqueConstraint("url", name="uq_job_url"),)
