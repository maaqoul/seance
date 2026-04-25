from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    DATABASE_URL: str = "postgresql+asyncpg://postgres:secret@localhost/seance"
    REDIS_URL: str = "redis://localhost:6379"

    JWT_SECRET: str = "change-me-in-production"
    JWT_ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 15
    REFRESH_TOKEN_EXPIRE_DAYS: int = 30

    AWS_ACCESS_KEY_ID: str = ""
    AWS_SECRET_ACCESS_KEY: str = ""
    S3_BUCKET: str = "seance-media"
    S3_REGION: str = "auto"
    S3_ENDPOINT_URL: str = ""  # set for Cloudflare R2

    ALLOWED_ORIGINS: list[str] = ["http://localhost:3000"]

    # Geo clustering radius for ghost entities (meters)
    ENTITY_CLUSTER_RADIUS_M: int = 100

    # Number of sighting cards returned per swipe batch
    SWIPE_BATCH_SIZE: int = 20


settings = Settings()
