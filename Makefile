SHELL := /bin/sh

# Ruff and Pyright come from the host's package manager (Homebrew or MacPorts
# on macOS, pacman on CachyOS). The tests use only the standard library, so
# there is no virtual environment to install them into.
PY_DIRS := scripts tests
TARGET_ARG := $(if $(FISH_CONFIG_DIR),--target "$(FISH_CONFIG_DIR)",)
TOPICS_ARG := $(if $(TOPICS),--topics "$(TOPICS)",)
SKIP_TOPICS_ARG := $(if $(SKIP_TOPICS),--skip-topics "$(SKIP_TOPICS)",)
DRY_RUN_ARG := $(if $(filter 1 true yes,$(DRY_RUN)),--dry-run,)
FORCE_ARG := $(if $(filter 1 true yes,$(FORCE)),--force,)
LINK_ARGS := $(TARGET_ARG) $(TOPICS_ARG) $(SKIP_TOPICS_ARG)

.DEFAULT_GOAL := help

.PHONY: help lint-python format-python test scan-secrets link unlink link-status

help: ## List every target
	@grep -E '^[a-zA-Z0-9_-]+:.*?## .*$$' $(MAKEFILE_LIST) \
	  | awk 'BEGIN {FS = ":.*?## "}; {printf "  \033[36m%-15s\033[0m %s\n", $$1, $$2}'

lint-python: ## Lint, format-check and type-check Python code with Ruff and Pyright
	ruff check $(PY_DIRS)
	ruff format --check $(PY_DIRS)
	pyright

format-python: ## Format scripts/ and tests/ with Ruff and apply safe fixes
	ruff format $(PY_DIRS)
	ruff check --fix $(PY_DIRS)

test: ## Run the isolated Fish configuration and link-manager tests
	python3 -m unittest discover -s tests

scan-secrets: ## Scan git history and staged/working diffs with gitleaks
	@sh -c '. ./.githooks/_gitleaks.sh && require_gitleaks scan && "$$GITLEAKS" git --redact --no-banner . && "$$GITLEAKS" git --pre-commit --staged --redact --no-banner . && "$$GITLEAKS" git --pre-commit --redact --no-banner .'

link: ## Symlink active dotfiles topics (fish, git, gh, installed terminals)
	python3 scripts/link.py link $(LINK_ARGS) $(FORCE_ARG) $(DRY_RUN_ARG)

unlink: ## Remove managed symlinks and Fish loader block for active topics
	python3 scripts/link.py unlink $(LINK_ARGS) $(DRY_RUN_ARG)

link-status: ## Show link status across active and skipped dotfiles topics
	python3 scripts/link.py status $(LINK_ARGS)
