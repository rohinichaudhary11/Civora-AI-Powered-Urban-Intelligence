from pydantic import model_validator
from pydantic_settings import BaseSettings, SettingsConfigDict

class Settings(BaseSettings):
    app_name: str = "NagarPravah API"
    frontend_url: str = "http://localhost:5173"
    database_url: str = "postgresql+psycopg://nagarpravah:nagarpravah_dev@localhost:5432/nagarpravah"
    demo_mode: bool = True
    qdrant_url: str = "http://localhost:6333"
    qdrant_api_key: str | None = None
    qdrant_collection: str = "nagar_pravah_knowledge"
    embedding_model: str = "all-MiniLM-L6-v2"
    semantic_similarity_threshold: float = 0.35
    auth_secret: str = "change-this-development-secret"
    access_token_minutes: int = 30
    refresh_token_days: int = 14
    environment: str = "development"
    cookie_secure: bool = False
    smtp_host: str | None = None
    smtp_port: int = 587
    smtp_username: str | None = None
    smtp_password: str | None = None
    smtp_sender: str | None = None
    dev_email_outbox: bool = True
    upload_dir: str = "runtime/uploads"

    @model_validator(mode="after")
    def validate_production_secret(self):
        if self.environment.lower() == "production" and (len(self.auth_secret) < 32 or self.auth_secret == "change-this-development-secret"):
            raise ValueError("AUTH_SECRET must be a strong 32+ character production secret")
        if self.environment.lower() == "production" and not self.cookie_secure:
            raise ValueError("COOKIE_SECURE must be true in production")
        return self
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

settings = Settings()
