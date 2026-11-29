"""Application settings loaded from environment variables."""
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """
    Uygulama ayarları.
    Pydantic, .env dosyasındaki değerleri okuyup otomatik validate eder.
    """

    # Application
    app_name: str = "CoffeeCell"
    app_env: str = "development"
    app_debug: bool = True

    # Database
    database_url: str

    # CORS
    cors_origins: str = "http://localhost:5173,http://localhost:3000"

        # QR HMAC
    qr_hmac_secret: str = "change-me-hmac-secret"

        # OpenAI
    openai_api_key: str = "sk-not-set"
    ai_model: str = "gpt-4o-mini"

    # ---------- Auth / JWT ----------
    jwt_secret_key: str = "change-me-in-production-use-openssl-rand-hex-32"
    jwt_algorithm: str = "HS256"
    jwt_access_token_expire_minutes: int = 15
    jwt_refresh_token_expire_days: int = 7

    # OTP (mock — case gereği sabit kod 1234)
    otp_mock_code: str = "1234"
    otp_expire_minutes: int = 5

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=False,
        extra="ignore",   # .env'de fazladan değişken varsa patlatma
    )

    @property
    def cors_origins_list(self) -> list[str]:
        """CORS origin'lerini virgülle ayrılmış string'den listeye çevir."""
        return [origin.strip() for origin in self.cors_origins.split(",")]


# Singleton — tüm uygulamada tek bir settings objesi
settings = Settings()