from abc import ABC, abstractmethod
from typing import List
from app.schemas import JobCreate


class BaseScraper(ABC):
    def __init__(self, source_name: str):
        self.source_name = source_name

    @abstractmethod
    def scrape(self) -> List[JobCreate]:
        pass

    def run(self) -> List[JobCreate]:
        try:
            jobs = self.scrape()
            print(f"[{self.source_name}] Scraped {len(jobs)} jobs")
            return jobs
        except Exception as e:
            print(f"[{self.source_name}] Scrape failed: {e}")
            return []
