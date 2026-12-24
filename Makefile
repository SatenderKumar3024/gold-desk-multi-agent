# Offline entry points after installation
.PHONY: test demo replay check backtest dashboard drills research
test:
	python -m unittest discover -s tests
demo:
	python -m src.pipeline
replay:
	python -m src.backtest
backtest: replay
dashboard:
	python -m examples.dashboard
drills:
	python -m src.drills
research:
	python -m src.research
check: test
	$(MAKE) -C legacy test
	python -m ruff format --check .
	python -m ruff check .
	python -m mypy src mcp_servers
