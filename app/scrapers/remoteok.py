import requests
from datetime import datetime
from typing import List
from app.schemas import JobCreate
from app.scrapers.base import BaseScraper


class RemoteOKScraper(BaseScraper):
    URL = "https://remoteok.com/api"
    HEADERS = {"User-Agent": "Mozilla/5.0 (compatible; JobAggregator/1.0)"}

    def __init__(self):
        super().__init__("remoteok")

    def scrape(self) -> List[JobCreate]:
        response = requests.get(self.URL, headers=self.HEADERS, timeout=30)
        response.raise_for_status()

        jobs = []
        for item in response.json():
            if not isinstance(item, dict) or "position" not in item:
                continue

            salary = None
            if item.get("salary_min") and item.get("salary_max"):
                salary = f"${item['salary_min']:,} - ${item['salary_max']:,}"

            posted_at = None
            if item.get("date"):
                try:
                    posted_at = datetime.fromisoformat(item["date"].replace("Z", "+00:00"))
                except ValueError:
                    pass

            jobs.append(
                JobCreate(
                    title=item.get("position", ""),
                    company=item.get("company", "Unknown"),
                    location=item.get("location") or "Remote",
                    salary=salary,
                    description=(item.get("description") or "")[:2000],
                    url=item.get("url", f"https://remoteok.com/l/{item.get('id', '')}"),
                    source=self.source_name,
                    tags=", ".join(item.get("tags", [])),
                    posted_at=posted_at,
                )
            )
        return jobs
