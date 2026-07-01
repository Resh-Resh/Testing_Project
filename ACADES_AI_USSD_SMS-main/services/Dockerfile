FROM python:3.12-slim

WORKDIR /code

RUN apt-get update && apt-get install -y \
    build-essential \
    && rm -rf /var/lib/apt/lists/*

COPY requirements.txt /code/requirements.txt
RUN pip install --no-cache-dir --upgrade pip
RUN pip install --no-cache-dir --default-timeout=100 --retries 5 -r /code/requirements.txt

COPY . /code

EXPOSE 8001

CMD ["uvicorn", "ai_service:app", "--host", "0.0.0.0", "--port", "8001"]