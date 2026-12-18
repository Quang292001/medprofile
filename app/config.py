from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    database_url: str = "sqlite:///./dev.db"
    jwt_secret: str = "dev-only-secret-change-me-0123456789"
    jwt_expire_minutes: int = 60
    llm_backend: str = "none"  # none | ollama
    ollama_url: str = "http://localhost:11434"
    ollama_model: str = "llama3.2:3b"
    llm_timeout_s: float = 60.0


settings = Settings()


def check_production_settings(s: Settings = settings) -> None:
    """Refuse to start on a real database with the default/short JWT secret."""
    if not s.database_url.startswith("sqlite") and (
        s.jwt_secret.startswith("dev-only") or s.jwt_secret.startswith("change-me") or len(s.jwt_secret) < 32
    ):
        raise RuntimeError("JWT_SECRET must be set to a random string of at least 32 characters")
