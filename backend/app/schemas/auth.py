"""Pydantic schemas for auth endpoints."""
from pydantic import BaseModel, Field


# ---------- Request ----------

class RegisterRequest(BaseModel):
    """Register isteği — GSM ile başlar, OTP gönderilir."""
    phone_number: str = Field(
        ...,
        min_length=10,
        max_length=15,
        pattern=r"^\+?\d{10,15}$",
        examples=["+905551234567"],
    )
    full_name: str = Field(..., min_length=2, max_length=100)
    email: str | None = Field(None, max_length=255)


class OTPVerifyRequest(BaseModel):
    """OTP doğrulama — phone + 4 haneli kod → JWT döner."""
    phone_number: str = Field(..., examples=["+905551234567"])
    code: str = Field(..., min_length=4, max_length=4, examples=["1234"])


class RefreshTokenRequest(BaseModel):
    refresh_token: str


# ---------- Response ----------

class OTPSentResponse(BaseModel):
    """OTP gönderildi onayı."""
    message: str = "OTP sent successfully"
    phone_number: str
    # Development'ta OTP'yi response'da göster (prod'da kaldırılır!)
    debug_otp: str | None = None


class TokenResponse(BaseModel):
    """JWT token çifti."""
    access_token: str
    refresh_token: str
    token_type: str = "bearer"