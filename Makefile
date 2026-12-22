# Offline entry points after installation
.PHONY: test demo replay check
test:
	python -m unittest discover -s tests
demo:
	python -m src.pipeline
replay:
	python -m src.backtest
check: test
	$(MAKE) -C legacy test
	python -m ruff format --check .
	python -m ruff check .
	python -m mypy src mcp_servers
