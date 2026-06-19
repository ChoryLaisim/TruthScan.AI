from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    app_name: str = "TruthScan AI"
    database_url: str = "postgresql://truthscan:truthscan@localhost:5432/truthscan"
    secret_key: str = "truthscan-dev-secret-change-in-production"
    upload_dir: str = "./uploads"
    max_file_size_mb: int = 50
    cors_origins: list[str] = ["http://localhost:3000"]

    class Config:
        env_file = ".env"


settings = Settings()
