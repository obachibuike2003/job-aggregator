import pytest
from datetime import datetime, timezone
from app import crud, schemas


def _make_job(**kwargs) -> schemas.JobCreate:
    defaults = dict(
        title="Backend Engineer",
        company="Acme Corp",
        location="Remote",
        url="https://example.com/jobs/1",
        source="remoteok",
    )
    defaults.update(kwargs)
    return schemas.JobCreate(**defaults)


class TestGetJobs:
    def test_returns_empty_when_no_jobs(self, db):
        assert crud.get_jobs(db) == []

    def test_returns_inserted_jobs(self, db):
        crud.upsert_jobs(db, [_make_job(url="https://example.com/jobs/crud-1")])
        results = crud.get_jobs(db)
        assert any(j.url == "https://example.com/jobs/crud-1" for j in results)

    def test_keyword_filters_by_title(self, db):
        crud.upsert_jobs(db, [
            _make_job(title="Python Developer", url="https://example.com/jobs/py-1"),
            _make_job(title="Java Engineer", url="https://example.com/jobs/java-1"),
        ])
        results = crud.get_jobs(db, keyword="Python")
        assert all("python" in j.title.lower() for j in results)

    def test_keyword_filters_by_description(self, db):
        crud.upsert_jobs(db, [
            _make_job(description="Expert in Django", url="https://example.com/jobs/desc-1"),
        ])
        results = crud.get_jobs(db, keyword="Django")
        assert len(results) >= 1

    def test_company_filter(self, db):
        crud.upsert_jobs(db, [
            _make_job(company="Stripe", url="https://example.com/jobs/stripe-1"),
        ])
        results = crud.get_jobs(db, company="stripe")
        assert all("stripe" in j.company.lower() for j in results)

    def test_source_filter(self, db):
        crud.upsert_jobs(db, [
            _make_job(source="himalayas", url="https://example.com/jobs/him-1"),
        ])
        results = crud.get_jobs(db, source="himalayas")
        assert all(j.source == "himalayas" for j in results)

    def test_skip_and_limit(self, db):
        urls = [f"https://example.com/jobs/page-{i}" for i in range(5)]
        crud.upsert_jobs(db, [_make_job(url=u) for u in urls])
        page = crud.get_jobs(db, skip=0, limit=2)
        assert len(page) <= 2


class TestGetJob:
    def test_returns_none_for_missing_id(self, db):
        assert crud.get_job(db, 99999) is None

    def test_returns_job_by_id(self, db):
        crud.upsert_jobs(db, [_make_job(url="https://example.com/jobs/byid-1")])
        jobs = crud.get_jobs(db)
        first = jobs[0]
        assert crud.get_job(db, first.id) is not None


class TestUpsertJobs:
    def test_inserts_new_jobs(self, db):
        before = crud.count_jobs(db)
        crud.upsert_jobs(db, [_make_job(url="https://example.com/jobs/new-1")])
        assert crud.count_jobs(db) == before + 1

    def test_skips_duplicate_url(self, db):
        job = _make_job(url="https://example.com/jobs/dup-1")
        crud.upsert_jobs(db, [job])
        before = crud.count_jobs(db)
        crud.upsert_jobs(db, [job])
        assert crud.count_jobs(db) == before

    def test_returns_new_count(self, db):
        jobs = [
            _make_job(url="https://example.com/jobs/cnt-1"),
            _make_job(url="https://example.com/jobs/cnt-2"),
        ]
        count = crud.upsert_jobs(db, jobs)
        assert count == 2

    def test_mixed_new_and_duplicate(self, db):
        existing = _make_job(url="https://example.com/jobs/mix-1")
        crud.upsert_jobs(db, [existing])
        new_job = _make_job(url="https://example.com/jobs/mix-2")
        count = crud.upsert_jobs(db, [existing, new_job])
        assert count == 1


class TestCountJobs:
    def test_count_increases_with_inserts(self, db):
        before = crud.count_jobs(db)
        crud.upsert_jobs(db, [_make_job(url="https://example.com/jobs/cnt-total-1")])
        assert crud.count_jobs(db) == before + 1


class TestCountBySource:
    def test_groups_by_source(self, db):
        crud.upsert_jobs(db, [
            _make_job(source="remoteok", url="https://example.com/jobs/src-1"),
            _make_job(source="remoteok", url="https://example.com/jobs/src-2"),
            _make_job(source="weworkremotely", url="https://example.com/jobs/src-3"),
        ])
        stats = crud.count_by_source(db)
        assert "remoteok" in stats
        assert "weworkremotely" in stats
        assert stats["remoteok"] >= 2
