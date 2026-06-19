from contextlib import asynccontextmanager
from fastapi import FastAPI
from app.database import Base, engine
from app.api.routes import router
from app.scrapers.scheduler import start_scheduler, run_all_scrapers


@asynccontextmanager
async def lifespan(app: FastAPI):
    Base.metadata.create_all(bind=engine)
    run_all_scrapers()
    scheduler = start_scheduler()
    yield
    scheduler.shutdown()


app = FastAPI(
    title="Job Aggregator API",
    description="Scrapes remote jobs from RemoteOK, We Work Remotely, and Himalayas. Deduplicates and stores in PostgreSQL.",
    version="1.0.0",
    lifespan=lifespan,
)

app.include_router(router, prefix="/api/v1")


@app.get("/health", tags=["health"])
def health():
    return {"status": "ok"}
