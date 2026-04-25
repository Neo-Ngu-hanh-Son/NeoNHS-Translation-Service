import logging
from contextlib import asynccontextmanager

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware

from app.models import (
    BatchTranslateRequest,
    BatchTranslateResponse,
    SingleTranslateRequest,
    SingleTranslateResponse,
    HealthResponse,
)
from app.translator import translator, LANG_MAP

# ── Logging ────────────────────────────────────────────────────────
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(name)s | %(message)s",
)
logger = logging.getLogger(__name__)


# ── Lifespan: load model khi startup ───────────────────────────────
@asynccontextmanager
async def lifespan(app: FastAPI):
    """Load NLLB-200 model vào RAM trước khi nhận request đầu tiên."""
    logger.info("Starting up NeoNHS Translation Service...")
    translator.load()
    yield
    logger.info("Shutting down...")


# ── FastAPI app ────────────────────────────────────────────────────
app = FastAPI(
    title="NeoNHS Translation Service",
    description="Self-hosted translation service using NLLB-200 (vi → en/ja/ko)",
    version="1.0.0",
    lifespan=lifespan,
)

# CORS — cho phép Spring Boot backend gọi vào
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],   # đổi thành domain BE cụ thể khi production
    allow_methods=["GET", "POST"],
    allow_headers=["*"],
)


# ── Endpoints ──────────────────────────────────────────────────────

@app.get("/health", response_model=HealthResponse, tags=["System"])
async def health_check():
    """Health check — Spring Boot dùng để kiểm tra service còn sống không."""
    return HealthResponse(
        status="ok",
        model="google-translate (googletrans)",
        supported_languages=list(LANG_MAP.keys()),
    )


@app.post("/translate/batch", response_model=BatchTranslateResponse, tags=["Translation"])
async def translate_batch(request: BatchTranslateRequest):
    """
    Dịch nhiều field cùng lúc từ tiếng Việt sang ngôn ngữ đích.

    Request body (y hệt format Spring Boot đang gửi lên Gemini):
    ```json
    {
      "targetLang": "ja",
      "fields": {
        "name": "Bãi biển Mỹ Khê",
        "shortDescription": "Bãi biển nổi tiếng tại Đà Nẵng"
      }
    }
    ```

    Response:
    ```json
    {
      "targetLang": "ja",
      "translations": {
        "name": "マイケービーチ",
        "shortDescription": "ダナンの有名なビーチ"
      }
    }
    ```
    """
    if not request.fields:
        raise HTTPException(status_code=400, detail="fields không được rỗng")

    try:
        translations = translator.translate_batch(request.fields, request.targetLang)
        return BatchTranslateResponse(
            targetLang=request.targetLang,
            translations=translations,
        )
    except RuntimeError as e:
        raise HTTPException(status_code=503, detail=f"Model chưa sẵn sàng: {e}")
    except Exception as e:
        logger.error(f"Batch translation error: {e}")
        # Fallback: trả về tiếng Việt gốc, không crash app
        return BatchTranslateResponse(
            targetLang=request.targetLang,
            translations=request.fields,
        )


@app.post("/translate/text", response_model=SingleTranslateResponse, tags=["Translation"])
async def translate_text(request: SingleTranslateRequest):
    """
    Dịch 1 đoạn văn bản đơn lẻ.
    Mapping với endpoint POST /api/translate/text bên Spring Boot.
    """
    if not request.text:
        raise HTTPException(status_code=400, detail="text không được rỗng")

    try:
        result = translator.translate(request.text, request.targetLang)
        return SingleTranslateResponse(result=result)
    except Exception as e:
        logger.error(f"Single translation error: {e}")
        return SingleTranslateResponse(result=request.text)


# ── Dev entrypoint ────────────────────────────────────────────────
if __name__ == "__main__":
    import uvicorn
    uvicorn.run("app.main:app", host="0.0.0.0", port=8000, reload=False)
