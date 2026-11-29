"""OpenAI client — Barista Bot için merkezi erişim."""
from openai import AsyncOpenAI

from app.core.config import settings

openai_client = AsyncOpenAI(api_key=settings.openai_api_key)