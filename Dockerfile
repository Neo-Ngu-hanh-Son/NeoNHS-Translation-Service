# Dockerfile cho HuggingFace Spaces
# Nhẹ hơn rất nhiều so với NLLB — không cần tải model AI

FROM python:3.11-slim

ENV PORT=7860
ENV HOST=0.0.0.0
ENV PYTHONUNBUFFERED=1

WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY app/ ./app/

# HF Spaces dùng user non-root
RUN useradd -m -u 1000 appuser && chown -R appuser:appuser /app
USER appuser

EXPOSE 7860

CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "7860"]
