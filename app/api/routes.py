import threading
from flask import Blueprint, request, jsonify, abort
from app.database import get_db
from app import crud, schemas
from app.scrapers.scheduler import run_all_scrapers

bp = Blueprint("jobs", __name__)


@bp.get("/jobs")
def list_jobs():
    db = get_db()
    jobs = crud.get_jobs(
        db,
        skip=request.args.get("skip", 0, type=int),
        limit=request.args.get("limit", 20, type=int),
        keyword=request.args.get("keyword"),
        company=request.args.get("company"),
        location=request.args.get("location"),
        source=request.args.get("source"),
    )
    return jsonify([schemas.Job.model_validate(j).model_dump(mode="json") for j in jobs])


@bp.get("/jobs/<int:job_id>")
def get_job(job_id):
    db = get_db()
    job = crud.get_job(db, job_id)
    if not job:
        abort(404)
    return jsonify(schemas.Job.model_validate(job).model_dump(mode="json"))


@bp.post("/scrape")
def trigger_scrape():
    thread = threading.Thread(target=run_all_scrapers, daemon=True)
    thread.start()
    return jsonify({"message": "Scraping started in background"}), 202


@bp.get("/stats")
def get_stats():
    db = get_db()
    return jsonify(
        schemas.StatsResponse(
            total_jobs=crud.count_jobs(db),
            sources=crud.count_by_source(db),
        ).model_dump()
    )
