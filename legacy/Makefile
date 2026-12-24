# Run from the checkout with Python 3.12.
.PHONY: test check demo backtest
test:
	python -m unittest discover -s tests
check:
	ruff check .
	ruff format --check .
	mypy src mcp_servers
	$(MAKE) test
demo:
	python -m src.pipeline
backtest:
	python -m src.backtest
