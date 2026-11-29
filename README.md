# Dormitory Management System

СӨЖ №15 — 31-нұсқа.

Студенттік жатақханаларды есепке алудың ақпараттық жүйесі.

## Technologies

- Python Flask
- PostgreSQL
- Docker Compose
- GitHub Actions
- Pytest
- Bash

## Functions

- Бөлмелерді тіркеу
- Студенттерді орналастыру
- Бос орындарды есептеу
- Тұру шарттарын сақтау
- Төлем қарыздарын есептеу
- Бөлме сыйымдылығын тексеру

## Run

cp .env.example .env

docker compose up -d --build

Application: http://localhost:5000
Healthcheck: http://localhost:5000/health
Automated testing: Pytest and Flake8.
