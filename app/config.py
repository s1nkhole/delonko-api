from pydantic_settings import BaseSettings, SettingsConfigDict

from app.constants import DEFAULT_DEVIATION_THRESHOLD_PCT, DEFAULT_MIN_COMPLETENESS


class Settings(BaseSettings):
    database_url: str = "postgresql+psycopg2://delonko:delonko@localhost:5432/delonko"
    deviation_threshold_pct: float = DEFAULT_DEVIATION_THRESHOLD_PCT
    min_completeness_to_submit: int = DEFAULT_MIN_COMPLETENESS

    # в .env лежат ещё POSTGRES_* для докера, они приложению не нужны
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")


settings = Settings()
