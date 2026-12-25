from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    data_dir: str = "data/raw"
    chunk_size: int = 1000
    chunk_overlap: int = 200

    embedding_model_name: str = (
        "sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2"
    )
    embedding_device: str = "cpu"

    qdrant_url: str = "http://localhost:6333"
    collection_name: str = "hr_documents"

    semantic_top_k: int = 20
    keyword_top_k: int = 20
    context_top_k: int = 5

    base_url: str = "https://openrouter.ai/api/v1"
    llm_model_name: str = "openrouter/free"
    openrouter_api_key: str = ""
    temperature: float = 0.2
    llm_timeout: int = 60

    db_path: str = "data/db/hr.db"
    eval_model_name: str = ""  # RAGAS judge; empty = llm_model_name


settings = Settings()
