import pytest
from app import crud, schemas


def _make_job(**kwargs) -> schemas.JobCreate:
    defaults = dict(
        title="API Test Job",
        company="Test Co",
        location="Remote",
        url="https://example.com/api/jobs/1",
        source="remoteok",
    )
    defaults.update(kwargs)
    return schemas.JobCreate(**defaults)


class TestHealth:
    def test_health_returns_ok(self, client):
        resp = client.get("/health")
        assert resp.status_code == 200
        assert resp.get_json() == {"status": "ok"}


class TestListJobs:
    def test_returns_200(self, client):
        resp = client.get("/api/v1/jobs")
        assert resp.status_code == 200
        assert isinstance(resp.get_json(), list)

    def test_keyword_query_param_accepted(self, client, db):
        crud.upsert_jobs(db, [_make_job(title="Go Developer", url="https://example.com/api/jobs/go-1")])
        resp = client.get("/api/v1/jobs?keyword=Go")
        assert resp.status_code == 200

    def test_source_filter(self, client, db):
        crud.upsert_jobs(db, [_make_job(source="himalayas", url="https://example.com/api/jobs/him-1")])
        resp = client.get("/api/v1/jobs?source=himalayas")
        assert resp.status_code == 200
        data = resp.get_json()
        assert all(j["source"] == "himalayas" for j in data)

    def test_limit_param(self, client, db):
        jobs = [_make_job(url=f"https://example.com/api/jobs/lim-{i}") for i in range(5)]
        crud.upsert_jobs(db, jobs)
        resp = client.get("/api/v1/jobs?limit=2")
        assert resp.status_code == 200
        assert len(resp.get_json()) <= 2

    def test_response_shape(self, client, db):
        crud.upsert_jobs(db, [_make_job(url="https://example.com/api/jobs/shape-1")])
        resp = client.get("/api/v1/jobs")
        assert resp.status_code == 200
        jobs = resp.get_json()
        if jobs:
            job = jobs[0]
            for field in ("id", "title", "company", "url", "source", "scraped_at"):
                assert field in job, f"missing field: {field}"


class TestGetJob:
    def test_returns_404_for_missing_job(self, client):
        resp = client.get("/api/v1/jobs/99999")
        assert resp.status_code == 404

    def test_returns_job_by_id(self, client, db):
        crud.upsert_jobs(db, [_make_job(url="https://example.com/api/jobs/byid-1")])
        jobs = crud.get_jobs(db)
        job_id = jobs[0].id
        resp = client.get(f"/api/v1/jobs/{job_id}")
        assert resp.status_code == 200
        assert resp.get_json()["id"] == job_id


class TestStats:
    def test_stats_returns_total_and_sources(self, client, db):
        crud.upsert_jobs(db, [
            _make_job(source="remoteok", url="https://example.com/api/jobs/stats-1"),
            _make_job(source="weworkremotely", url="https://example.com/api/jobs/stats-2"),
        ])
        resp = client.get("/api/v1/stats")
        assert resp.status_code == 200
        data = resp.get_json()
        assert "total_jobs" in data
        assert "sources" in data
        assert isinstance(data["total_jobs"], int)
        assert isinstance(data["sources"], dict)


class TestScrape:
    def test_trigger_scrape_returns_202(self, client, mocker):
        mocker.patch("app.api.routes.run_all_scrapers")
        resp = client.post("/api/v1/scrape")
        assert resp.status_code == 202
        assert "message" in resp.get_json()
