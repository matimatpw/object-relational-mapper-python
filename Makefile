.PHONY: test, start, install_v, install, uncache, lock

test:
	# Runs pytest for the specified file
	pytest

start:
	# Runs the main Python script
	pdm run python src/zprp_orm_group_1_2024z/main.py

install_v:
	# Installs the required dependencies with verbose and
	# creates a virtual environment(if not already created)
	pdm install -v

install:
	# Installs the required dependencies and
	# creates a virtual environment(if not already created)
	pdm install

uncache:
	pdm cache clear

lock:
	pdm lock


