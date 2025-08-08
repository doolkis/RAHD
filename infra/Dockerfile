FROM python:3.11-slim
WORKDIR /app

# Függőségek
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Kód
COPY . .

ENV PYTHONUNBUFFERED=1
CMD ["python", "-m", "interface.rahd_interface"]
