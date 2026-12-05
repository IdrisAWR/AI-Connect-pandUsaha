FROM python:3.12-slim

WORKDIR /app

# Install dependency dulu (biar cache build lebih cepat)
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Download model embedding saat build (biar start server cepat)
RUN python -c "from sentence_transformers import SentenceTransformer; SentenceTransformer('intfloat/multilingual-e5-small')"

COPY . .

# Hugging Face Spaces pakai port 7860
EXPOSE 7860
CMD ["uvicorn", "main:app", "--host", "0.0.0.0", "--port", "7860"]
