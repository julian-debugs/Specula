from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    specula_api_key: str = ""
    database_url: str = "postgresql+psycopg://specula:change-me@db:5432/specula"
    ollama_base_url: str = "http://ollama:11434"
    embedding_model: str = "nomic-embed-text"
    llm_providers: str = "openrouter,ollama"
    openrouter_api_key: str = ""
    openrouter_model: str = "meta-llama/llama-3.3-70b-instruct:free"
    ollama_chat_model: str = "qwen2.5:3b"
    hn_api_url: str = "https://hn.algolia.com/api/v1"
    hn_lookback_days: int = 7
    hn_max_results: int = 30


settings = Settings()
