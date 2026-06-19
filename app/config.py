from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    DATABASE_URL: str = "postgresql://user:password@localhost:5432/jobs_db"
    SCRAPE_INTERVAL_HOURS: int = 6

    class Config:
        env_file = ".env"


settings = Settings()
