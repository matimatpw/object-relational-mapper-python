.PHONY: test, start, orm, install_v, install, uncache, lock, db, add, activate, connect_postgresql, connect_mysql, format

test:
	# Runs pytest for the specified file
	pytest

test_cov:
	# Runs pytest with coverage
	pytest --cov=src

start:
	# Runs the main Python script
	pdm run python src/zprp_orm_group_1_2024z/main.py

database ?= postgres
migration_number ?= 1

orm:
	# Runs the migration orm
	pdm run python src/zprp_orm_group_1_2024z/scripts/orm.py ${op} --database=${database} --migration_number=${migration_number}

install_v:
	# Installs the required dependencies with verbose and
	# creates a virtual environment(if not already created)
	pdm install -v

install:
	# Installs the required dependencies and
	# creates a virtual environment(if not already created)
	pdm install

uncache:
	# Clears the pdm cache
	pdm cache clear

lock:
	# Full dependency resolution, even if the lock file is already up to date.
	pdm lock

add:
	# Adds a package to the project
	# Example: make add p="package_name"
	pdm add $(p)

activate:
	# Prints the command to activate the virtual environment
	# Copy thecommand below to activate the virtual environment
	@pdm venv activate

connect_postgresql:
	# Connects to the PostgreSQL database
	psql -U postgres -W -h localhost -p 5432

connect_mysql:
	# Connects to the MySQL database
	mysql -h 127.0.0.1 -P 3306 -u user -p --database=database

format:
	# Formats the code using black
	pdm run black src/zprp_orm_group_1_2024z

db:
	# Creates the database (Make sure you have docker engine running)
	docker compose build && docker compose up

db_d:
	# Creates the database in detached mode
	docker compose build && docker compose up -d
db_clear:
	# Shutdowns the database and removes volumes
	docker compose down -v --remove-orphans
black:
	# Formats the code using black
	pdm run black src/zprp_orm_group_1_2024z