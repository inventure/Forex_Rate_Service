DOCKER_COMPOSE_FILE = docker-compose.yaml
JFROG_USERNAME := $(shell cat ~/.ivy2/.credentials | awk '{split($$0,tokens,"^user="); if (length(tokens[2])>0) print tokens[2]}')
JFROG_PASSWORD := $(shell cat ~/.ivy2/.credentials | awk '{split($$0,tokens,"^password="); if (length(tokens[2])>0) print tokens[2]}')

ifndef JFROG_USERNAME
    $(error JFROG_USERNAME is not set)
endif
ifndef JFROG_PASSWORD
    $(error JFROG_PASSWORD is not set)
endif
export JFROG_USERNAME
export JFROG_PASSWORD

prepare:
	cp .env.example .env
	pre-commit install

build:
	docker-compose -f $(DOCKER_COMPOSE_FILE) build

up:
	docker-compose -f $(DOCKER_COMPOSE_FILE) up --build -d

logs:
	docker-compose -f $(DOCKER_COMPOSE_FILE) logs -f

down:
	docker-compose -f $(DOCKER_COMPOSE_FILE) down

all-tests:
	pytest -v -x --cov=app --cov-report term-missing

unit-tests:
	pytest -v -x --cov=app --cov-report term-missing tests/unit_tests

integration-tests:
	pytest -v -x --cov=app --cov-report term-missing tests/integration

restart-app:
	docker-compose -f $(DOCKER_COMPOSE_FILE) restart app
