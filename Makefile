SHELL := /bin/sh

# Ruff and Pyright come from the host's package manager (Homebrew or MacPorts
# on macOS, pacman on CachyOS). The tests use only the standard library, so
# there is no virtual environment to install them into.
PY_DIRS := tests

.DEFAULT_GOAL := help

.PHONY: help lint-python format-python test

help: ## List every target
	@grep -E '^[a-zA-Z0-9_-]+:.*?## .*$$' $(MAKEFILE_LIST) \
	  | awk 'BEGIN {FS = ":.*?## "}; {printf "  \033[36m%-15s\033[0m %s\n", $$1, $$2}'

lint-python: ## Lint, format-check and type-check tests/ with Ruff and Pyright
	ruff check $(PY_DIRS)
	ruff format --check $(PY_DIRS)
	pyright

format-python: ## Format tests/ with Ruff and apply its safe fixes
	ruff format $(PY_DIRS)
	ruff check --fix $(PY_DIRS)

test: ## Run the isolated Fish configuration tests
	python3 -m unittest discover -s tests
