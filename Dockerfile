FROM python:3.12-slim


ENV PYTHONDONTWRITEBYTECODE=1
ENV PYTHONUNBUFFERED=1
ENV HOME=/app

RUN pip install --upgrade pip
WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY . .


RUN groupadd -r groupdjango && \
    useradd -r -g groupdjango -d /app userdj

RUN chown -R userdj:groupdjango /app

user userdj