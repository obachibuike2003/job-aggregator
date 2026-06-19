import pytest
from unittest.mock import MagicMock, patch
from app.scrapers.remoteok import RemoteOKScraper
from app.scrapers.weworkremotely import WeWorkRemotelyScraper
from app.scrapers.base import BaseScraper


# ---------------------------------------------------------------------------
# BaseScraper
# ---------------------------------------------------------------------------

class ConcreteScaper(BaseScraper):
    def __init__(self, jobs=None, raise_error=False):
        super().__init__("test_source")
        self._jobs = jobs or []
        self._raise = raise_error

    def scrape(self):
        if self._raise:
            raise RuntimeError("scrape failed")
        return self._jobs


class TestBaseScraper:
    def test_run_returns_scraped_jobs(self):
        from app.schemas import JobCreate
        job = JobCreate(title="T", company="C", url="https://x.com/1", source="test_source")
        scraper = ConcreteScaper(jobs=[job])
        assert scraper.run() == [job]

    def test_run_returns_empty_list_on_exception(self):
        scraper = ConcreteScaper(raise_error=True)
        assert scraper.run() == []

    def test_source_name_set(self):
        assert ConcreteScaper().source_name == "test_source"


# ---------------------------------------------------------------------------
# RemoteOKScraper
# ---------------------------------------------------------------------------

REMOTEOK_API_RESPONSE = [
    {"legal": True},  # non-job header item
    {
        "id": "123",
        "position": "Python Developer",
        "company": "Acme Corp",
        "location": "Remote",
        "salary_min": 80000,
        "salary_max": 120000,
        "description": "Build great things",
        "url": "https://remoteok.com/l/123",
        "tags": ["python", "django"],
        "date": "2024-01-15T00:00:00Z",
    },
    {
        "id": "124",
        "position": "Go Engineer",
        "company": "Beta LLC",
        "location": "",
        "salary_min": None,
        "salary_max": None,
        "description": None,
        "url": "",
        "tags": [],
        "date": "not-a-date",
    },
]


class TestRemoteOKScraper:
    @pytest.fixture()
    def mock_response(self, mocker):
        resp = mocker.Mock()
        resp.raise_for_status = mocker.Mock()
        resp.json.return_value = REMOTEOK_API_RESPONSE
        mocker.patch("requests.get", return_value=resp)
        return resp

    def test_skips_non_job_items(self, mock_response):
        jobs = RemoteOKScraper().scrape()
        assert all(j.title != "" for j in jobs)

    def test_parses_title_and_company(self, mock_response):
        jobs = RemoteOKScraper().scrape()
        titles = [j.title for j in jobs]
        assert "Python Developer" in titles

    def test_parses_salary_range(self, mock_response):
        jobs = RemoteOKScraper().scrape()
        py_job = next(j for j in jobs if j.title == "Python Developer")
        assert py_job.salary == "$80,000 - $120,000"

    def test_salary_none_when_missing(self, mock_response):
        jobs = RemoteOKScraper().scrape()
        go_job = next(j for j in jobs if j.title == "Go Engineer")
        assert go_job.salary is None

    def test_parses_tags(self, mock_response):
        jobs = RemoteOKScraper().scrape()
        py_job = next(j for j in jobs if j.title == "Python Developer")
        assert py_job.tags == "python, django"

    def test_empty_tags(self, mock_response):
        jobs = RemoteOKScraper().scrape()
        go_job = next(j for j in jobs if j.title == "Go Engineer")
        assert go_job.tags == ""

    def test_falls_back_to_remote_location(self, mock_response):
        jobs = RemoteOKScraper().scrape()
        go_job = next(j for j in jobs if j.title == "Go Engineer")
        assert go_job.location == "Remote"

    def test_parses_posted_at(self, mock_response):
        jobs = RemoteOKScraper().scrape()
        py_job = next(j for j in jobs if j.title == "Python Developer")
        assert py_job.posted_at is not None

    def test_ignores_bad_date(self, mock_response):
        jobs = RemoteOKScraper().scrape()
        go_job = next(j for j in jobs if j.title == "Go Engineer")
        assert go_job.posted_at is None

    def test_source_name(self, mock_response):
        jobs = RemoteOKScraper().scrape()
        assert all(j.source == "remoteok" for j in jobs)

    def test_raises_on_http_error(self, mocker):
        resp = mocker.Mock()
        resp.raise_for_status.side_effect = Exception("HTTP 429")
        mocker.patch("requests.get", return_value=resp)
        with pytest.raises(Exception):
            RemoteOKScraper().scrape()


# ---------------------------------------------------------------------------
# WeWorkRemotelyScraper
# ---------------------------------------------------------------------------

WWR_HTML = """
<html><body>
  <ul>
    <li class="feature">
      <a href="/remote-jobs/123-python-dev">
        <span class="company">Dev Inc</span>
        <span class="title">Python Developer</span>
        <span class="region">Worldwide</span>
      </a>
    </li>
    <li class="feature">
      <span class="company">No Link Co</span>
      <span class="title">No Link Job</span>
    </li>
  </ul>
</body></html>
"""


class TestWeWorkRemotelyScraper:
    @pytest.fixture()
    def mock_response(self, mocker):
        resp = mocker.Mock()
        resp.raise_for_status = mocker.Mock()
        resp.text = WWR_HTML
        mocker.patch("requests.get", return_value=resp)
        return resp

    def test_parses_job_title(self, mock_response):
        scraper = WeWorkRemotelyScraper()
        jobs = scraper._scrape_category("https://weworkremotely.com/categories/remote-programming-jobs")
        assert any(j.title == "Python Developer" for j in jobs)

    def test_parses_company(self, mock_response):
        scraper = WeWorkRemotelyScraper()
        jobs = scraper._scrape_category("https://weworkremotely.com/categories/remote-programming-jobs")
        assert any(j.company == "Dev Inc" for j in jobs)

    def test_parses_location(self, mock_response):
        scraper = WeWorkRemotelyScraper()
        jobs = scraper._scrape_category("https://weworkremotely.com/categories/remote-programming-jobs")
        job = next(j for j in jobs if j.title == "Python Developer")
        assert job.location == "Worldwide"

    def test_skips_items_without_link(self, mock_response):
        scraper = WeWorkRemotelyScraper()
        jobs = scraper._scrape_category("https://weworkremotely.com/categories/remote-programming-jobs")
        assert all(j.title != "No Link Job" for j in jobs)

    def test_builds_full_url(self, mock_response):
        scraper = WeWorkRemotelyScraper()
        jobs = scraper._scrape_category("https://weworkremotely.com/categories/remote-programming-jobs")
        job = next(j for j in jobs if j.title == "Python Developer")
        assert job.url.startswith("https://weworkremotely.com")

    def test_source_name(self, mock_response):
        scraper = WeWorkRemotelyScraper()
        jobs = scraper._scrape_category("https://weworkremotely.com/categories/remote-programming-jobs")
        assert all(j.source == "weworkremotely" for j in jobs)

    def test_scrape_calls_all_categories(self, mocker):
        resp = mocker.Mock()
        resp.raise_for_status = mocker.Mock()
        resp.text = WWR_HTML
        mock_get = mocker.patch("requests.get", return_value=resp)
        WeWorkRemotelyScraper().scrape()
        assert mock_get.call_count == len(WeWorkRemotelyScraper.CATEGORIES)
