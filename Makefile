.PHONY: test, start

test:
	# Runs pytest for the specified file
	pytest

start:
	# Runs the main Python script
	pdm run python src/zprp_orm_group_1_2024z/main.py
