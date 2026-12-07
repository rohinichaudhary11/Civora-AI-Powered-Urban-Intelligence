from pydantic import model_validator
from pydantic_settings import BaseSettings, SettingsConfigDict

class Settings(BaseSettings):
    app_name: str = "Civora API"
    frontend_url: str = "http://localhost:5173"
    database_url: str = "postgresql+psycopg://civora:civora_dev@localhost:5432/civora"
    demo_mode: bool = True
    qdrant_url: str = "http://localhost:6333"
    qdrant_api_key: str | None = None
    qdrant_collection: str = "civora_knowledge"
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
    default_page_size: int = 25
    max_page_size: int = 500

    @model_validator(mode="after")
    def validate_production_secret(self):
        if self.environment.lower() == "production" and (len(self.auth_secret) < 32 or self.auth_secret == "change-this-development-secret"):
            raise ValueError("AUTH_SECRET must be a strong 32+ character production secret")
        if self.environment.lower() == "production" and not self.cookie_secure:
            raise ValueError("COOKIE_SECURE must be true in production")
        if self.default_page_size < 1 or self.max_page_size < 1 or self.default_page_size > self.max_page_size:
            raise ValueError("DEFAULT_PAGE_SIZE and MAX_PAGE_SIZE must be positive, with DEFAULT_PAGE_SIZE no greater than MAX_PAGE_SIZE")
        return self
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

settings = Settings()
