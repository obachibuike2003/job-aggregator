import time
from typing import List
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from webdriver_manager.chrome import ChromeDriverManager
from app.schemas import JobCreate
from app.scrapers.base import BaseScraper


class HimalayasScraper(BaseScraper):
    URL = "https://himalayas.app/jobs"

    def __init__(self):
        super().__init__("himalayas")

    def _get_driver(self) -> webdriver.Chrome:
        options = Options()
        options.add_argument("--headless")
        options.add_argument("--no-sandbox")
        options.add_argument("--disable-dev-shm-usage")
        options.add_argument("--disable-gpu")
        options.add_argument("user-agent=Mozilla/5.0 (compatible; JobAggregator/1.0)")
        service = Service(ChromeDriverManager().install())
        return webdriver.Chrome(service=service, options=options)

    def scrape(self) -> List[JobCreate]:
        driver = self._get_driver()
        jobs = []
        try:
            driver.get(self.URL)
            WebDriverWait(driver, 15).until(
                EC.presence_of_element_located((By.CSS_SELECTOR, "article, [data-testid='job-card']"))
            )
            time.sleep(2)

            cards = driver.find_elements(By.CSS_SELECTOR, "article, [data-testid='job-card']")
            for card in cards[:50]:
                try:
                    title = card.find_element(By.CSS_SELECTOR, "h2, h3").text.strip()
                    company = card.find_element(By.CSS_SELECTOR, "p, span.company").text.strip()
                    link = card.find_element(By.TAG_NAME, "a").get_attribute("href")

                    location_els = card.find_elements(By.CSS_SELECTOR, ".location, [data-testid='location']")
                    location = location_els[0].text.strip() if location_els else "Remote"

                    salary_els = card.find_elements(By.CSS_SELECTOR, ".salary, [data-testid='salary']")
                    salary = salary_els[0].text.strip() if salary_els else None

                    if title and link:
                        jobs.append(
                            JobCreate(
                                title=title,
                                company=company,
                                location=location,
                                salary=salary,
                                url=link,
                                source=self.source_name,
                            )
                        )
                except Exception:
                    continue
        finally:
            driver.quit()
        return jobs
