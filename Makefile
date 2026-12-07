.PHONY: install lint format test security run docker-build docker-run

install:
	pip install -r requirements-dev.txt

lint:
	flake8 app tests
	black --check app tests

format:
	black app tests

test:
	pytest

security:
	bandit -r app

run:
	python run.py

docker-build:
	docker build -t task-api:latest .

docker-run:
	docker run -p 5000:5000 task-api:latest
