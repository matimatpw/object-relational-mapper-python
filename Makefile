.PHONY: run_tests run_main

run_tests:
	# Runs pytest for the specified file
	pdm run pytest tests/test_managers/simple_tests.py

run_main:
	# Runs the main Python script
	pdm run python tests/main.py
