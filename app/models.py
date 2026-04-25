from pydantic import BaseModel
from typing import Literal

SupportedLanguage = Literal["vi", "en", "ja", "ko"]

class BatchTranslateRequest(BaseModel):
    """
    Request body cho POST /translate/batch
    Mapping với TranslationController.java bên Spring Boot:
      { "targetLang": "ja", "fields": { "name": "...", "desc": "..." } }
    """
    fields: dict[str, str]
    targetLang: SupportedLanguage

class BatchTranslateResponse(BaseModel):
    targetLang: str
    translations: dict[str, str]

class SingleTranslateRequest(BaseModel):
    text: str
    targetLang: SupportedLanguage

class SingleTranslateResponse(BaseModel):
    result: str

class HealthResponse(BaseModel):
    status: str
    model: str
    supported_languages: list[str]
