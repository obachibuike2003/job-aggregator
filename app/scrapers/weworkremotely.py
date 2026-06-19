import requests
from bs4 import BeautifulSoup
from typing import List
from app.schemas import JobCreate
from app.scrapers.base import BaseScraper


class WeWorkRemotelyScraper(BaseScraper):
    BASE_URL = "https://weworkremotely.com"
    CATEGORIES = [
        "/categories/remote-programming-jobs",
        "/categories/remote-design-jobs",
        "/categories/remote-devops-sysadmin-jobs",
        "/categories/remote-management-finance-jobs",
    ]
    HEADERS = {"User-Agent": "Mozilla/5.0 (compatible; JobAggregator/1.0)"}

    def __init__(self):
        super().__init__("weworkremotely")

    def scrape(self) -> List[JobCreate]:
        jobs = []
        for path in self.CATEGORIES:
            jobs.extend(self._scrape_category(f"{self.BASE_URL}{path}"))
        return jobs

    def _scrape_category(self, url: str) -> List[JobCreate]:
        response = requests.get(url, headers=self.HEADERS, timeout=30)
        response.raise_for_status()
        soup = BeautifulSoup(response.text, "lxml")

        jobs = []
        for article in soup.select("li.feature"):
            try:
                title_el = article.select_one(".title")
                company_el = article.select_one(".company")
                region_el = article.select_one(".region")
                link_el = article.select_one("a[href*='/remote-jobs/']")

                if not title_el or not link_el:
                    continue

                jobs.append(
                    JobCreate(
                        title=title_el.get_text(strip=True),
                        company=company_el.get_text(strip=True) if company_el else "Unknown",
                        location=region_el.get_text(strip=True) if region_el else "Remote",
                        url=f"{self.BASE_URL}{link_el['href']}",
                        source=self.source_name,
                    )
                )
            except Exception:
                continue
        return jobs
