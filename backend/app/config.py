from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    database_url: str = "postgresql+psycopg2://spetion:spetion@localhost:5432/spetion_exam"
    redis_url: str = "redis://localhost:6379/0"

    jwt_secret: str = "change-me"
    jwt_algorithm: str = "HS256"
    access_token_expire_minutes: int = 30
    refresh_token_expire_days: int = 14

    s3_endpoint_url: str = "http://localhost:9000"
    s3_access_key: str = "spetion"
    s3_secret_key: str = "spetion123"
    s3_bucket: str = "exam-uploads"

    # "s3" (default, MinIO/real S3 — the decided prod path) or "local" (a
    # plain-disk fallback for developing without Docker/MinIO running).
    storage_backend: str = "s3"
    local_storage_dir: str = "./local_storage"

    # Runs Celery tasks synchronously in-process instead of enqueueing to
    # Redis — only for developing without Docker/Redis running. Never the
    # default; the decided architecture never parses inline in the request.
    celery_eager: bool = False

    # Explicit path to the tesseract binary, only needed when it isn't on
    # PATH (e.g. a fresh Windows install via winget doesn't propagate PATH
    # to already-running parent processes/terminals until they're
    # restarted) — leave unset once `tesseract --version` works from a
    # plain shell. Never needed in prod (installed via apt, always on PATH).
    tesseract_cmd: str | None = None

    # AI grading of short-answer questions (ai_grading_service.py). None
    # means the feature is unconfigured — grade_attempt then awards 0
    # points with an explanatory feedback string instead of crashing the
    # whole submit, since a missing key must never break exam submission.
    anthropic_api_key: str | None = None

    # Shared secret for the ERP's read-only /api/v1/integration endpoints.
    # None = those endpoints are switched off (404).
    erp_api_key: str | None = None


settings = Settings()
