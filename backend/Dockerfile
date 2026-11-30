FROM python:3.11-slim
WORKDIR /app
ENV PYTHONDONTWRITEBYTECODE=1
ENV PYTHONUNBUFFERED=1
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY . .
ENV WEB_CONCURRENCY=1
EXPOSE 8000
CMD ["sh", "-c", "exec gunicorn -w \"${WEB_CONCURRENCY:-1}\" -k uvicorn.workers.UvicornWorker main:app --bind 0.0.0.0:8000 --timeout 300 --forwarded-allow-ips \"${FORWARDED_ALLOW_IPS:-*}\""]