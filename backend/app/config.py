from pydantic import Field, model_validator
from pydantic_settings import BaseSettings, SettingsConfigDict
from urllib.parse import quote


class Settings(BaseSettings):
    app_name: str = "Civora API"
    frontend_url: str = "http://localhost:5173"
    database_url: str = ""
    db_name: str = Field("civora_db", validation_alias="DB_NAME")
    db_user: str = Field("postgres", validation_alias="DB_USER")
    db_password: str = Field("", validation_alias="DB_PASSWORD")
    db_host: str = Field("127.0.0.1", validation_alias="DB_HOST")
    db_port: str = Field("5432", validation_alias="DB_PORT")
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
        if (
            not self.database_url
            or self.db_name != "civora_db"
            or self.db_user != "postgres"
            or self.db_password
            or self.db_host != "127.0.0.1"
            or self.db_port != "5432"
        ):
            self.database_url = "postgresql+psycopg://{user}:{password}@{host}:{port}/{name}".format(
                user=quote(self.db_user, safe=""),
                password=quote(self.db_password, safe=""),
                host=self.db_host,
                port=self.db_port,
                name=self.db_name,
            )
        if self.environment.lower() == "production" and (len(self.auth_secret) < 32 or self.auth_secret == "change-this-development-secret"):
            raise ValueError("AUTH_SECRET must be a strong 32+ character production secret")
        if self.environment.lower() == "production" and not self.cookie_secure:
            raise ValueError("COOKIE_SECURE must be true in production")
        if self.default_page_size < 1 or self.max_page_size < 1 or self.default_page_size > self.max_page_size:
            raise ValueError("DEFAULT_PAGE_SIZE and MAX_PAGE_SIZE must be positive, with DEFAULT_PAGE_SIZE no greater than MAX_PAGE_SIZE")
        return self
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

settings = Settings()
