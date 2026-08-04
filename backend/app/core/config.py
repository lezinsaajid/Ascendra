from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Application settings loaded from environment variables."""

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=False,
        extra="ignore",
    )

    app_name: str = "Jobseeker"
    app_env: str = "development"
    debug: bool = True

    database_url: str = "postgresql+psycopg2://jobseeker:jobseeker@localhost:5432/jobseeker"

    secret_key: str = "change-me-to-a-long-random-string"
    access_token_expire_minutes: int = 15
    refresh_token_expire_days: int = 7

    cors_origins: str = "http://localhost:4200,http://127.0.0.1:4200,http://127.0.0.1:62616,https://ascendra-ruby.vercel.app"

    refresh_token_cookie_name: str = "refresh_token"
    refresh_token_cookie_path: str = "/"
    cookie_secure: bool = False
    cookie_samesite: str = "lax"

    upload_dir: str = "uploads"
    max_upload_size_mb: int = 5
    allowed_upload_extensions: str = ".pdf,.docx"

    @property
    def cors_origin_list(self) -> list[str]:
        return [origin.strip() for origin in self.cors_origins.split(",") if origin.strip()]

    @property
    def allowed_extensions(self) -> set[str]:
        return {ext.strip().lower() for ext in self.allowed_upload_extensions.split(",") if ext.strip()}

    @property
    def max_upload_size_bytes(self) -> int:
        return self.max_upload_size_mb * 1024 * 1024


settings = Settings()
