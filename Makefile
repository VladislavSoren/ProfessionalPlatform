PYTHON ?= python3
.PHONY: test check up up-dev down demo

test:
	cd pro_platform && $(PYTHON) manage.py test --settings=pro_platform.settings_test

check: test
	cd pro_platform && $(PYTHON) manage.py check --settings=pro_platform.settings_test

up:
	docker compose up --build -d

down:
	docker compose down

demo:
	docker compose exec web python manage.py loaddata shop_projects/fixtures/users.json shop_projects/fixtures/all_data.json

up-dev:
	docker compose -f docker-compose.yml -f docker-compose.dev.yml up --build -d
