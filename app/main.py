import atexit
from flask import Flask
from app.database import Base, engine, close_db
from app.api.routes import bp


def create_app(testing=False):
    app = Flask(__name__)
    app.config["TESTING"] = testing

    app.teardown_appcontext(close_db)
    app.register_blueprint(bp, url_prefix="/api/v1")

    @app.get("/health")
    def health():
        return {"status": "ok"}

    if not testing:
        with app.app_context():
            Base.metadata.create_all(bind=engine)

        from app.scrapers.scheduler import start_scheduler, run_all_scrapers
        run_all_scrapers()
        scheduler = start_scheduler()
        atexit.register(scheduler.shutdown)

    return app
