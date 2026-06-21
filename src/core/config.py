from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    # App
    ENV: str = "development"
    LOG_LEVEL: str = "INFO"

    # Database
    DATABASE_URL: str = "postgresql+asyncpg://postgres:postgres@localhost:5432/leadgen"

    # Redis / Celery
    REDIS_URL: str = "redis://localhost:6379/0"

    # AI
    OPENAI_API_KEY: str = ""
    ANTHROPIC_API_KEY: str = ""

    # CRM
    SALESFORCE_USERNAME: str = ""
    SALESFORCE_PASSWORD: str = ""
    SALESFORCE_TOKEN: str = ""
    HUBSPOT_API_KEY: str = ""
    ZOHO_CLIENT_ID: str = ""
    ZOHO_CLIENT_SECRET: str = ""

    # Observability
    SENTRY_DSN: str = ""

    # Notion CRM
    NOTION_TOKEN: str = ""
    NOTION_LEADS_DB: str = ""

    # Data sources
    SERPAPI_KEY: str = ""

    # Lead scoring thresholds
    HOT_LEAD_THRESHOLD: int = 70
    WARM_LEAD_THRESHOLD: int = 30


settings = Settings()
