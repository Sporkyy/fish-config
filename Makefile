SHELL := /bin/sh

# Ruff and Pyright come from the host's package manager (Homebrew or MacPorts
# on macOS, pacman on CachyOS). The tests use only the standard library, so
# there is no virtual environment to install them into.
PY_DIRS := scripts tests
SHELL_FILES := .githooks/_gitleaks.sh .githooks/pre-commit .githooks/pre-push

# Markdown tooling is pinned in package.json/package-lock.json and run from node_modules,
# never a global npm install, which drifts between machines. Prettier formats (prose wrapped
# at 100, tables aligned); markdownlint checks what a formatter cannot.
MD_BIN := node_modules/.bin
MD_FILES := '**/*.md'

TARGET_ARG := $(if $(FISH_CONFIG_DIR),--target "$(FISH_CONFIG_DIR)",)
TOPICS_ARG := $(if $(TOPICS),--topics "$(TOPICS)",)
SKIP_TOPICS_ARG := $(if $(SKIP_TOPICS),--skip-topics "$(SKIP_TOPICS)",)
DRY_RUN_ARG := $(if $(filter 1 true yes,$(DRY_RUN)),--dry-run,)
FORCE_ARG := $(if $(filter 1 true yes,$(FORCE)),--force,)
LINK_ARGS := $(TARGET_ARG) $(TOPICS_ARG) $(SKIP_TOPICS_ARG)

.DEFAULT_GOAL := help

.PHONY: help md-tools format-md lint-md lint-python format-python lint-shell lint-fish \
	lint format test scan-secrets check link unlink link-status

help: ## List every target
	@grep -E '^[a-zA-Z0-9_-]+:.*?## .*$$' $(MAKEFILE_LIST) \
	  | awk 'BEGIN {FS = ":.*?## "}; {printf "  \033[36m%-15s\033[0m %s\n", $$1, $$2}'

node_modules/.package-lock.json: package.json package-lock.json
	npm ci --no-audit --no-fund

md-tools: node_modules/.package-lock.json ## Install pinned Markdown tools into node_modules

format-md: md-tools ## Format Markdown (Prettier), then apply markdownlint fixes
	$(MD_BIN)/prettier --write $(MD_FILES)
	$(MD_BIN)/markdownlint --fix --ignore-path .gitignore $(MD_FILES)

lint-md: md-tools ## Check Markdown formatting (Prettier) and lint (markdownlint)
	$(MD_BIN)/prettier --check $(MD_FILES)
	$(MD_BIN)/markdownlint --ignore-path .gitignore $(MD_FILES)

lint-python: ## Lint, format-check and type-check Python code with Ruff and Pyright
	ruff check $(PY_DIRS)
	ruff format --check $(PY_DIRS)
	pyright

format-python: ## Format scripts/ and tests/ with Ruff and apply safe fixes
	ruff format $(PY_DIRS)
	ruff check --fix $(PY_DIRS)

lint-shell: ## Lint POSIX shell hooks with ShellCheck
	shellcheck -x $(SHELL_FILES)

lint-fish: ## Parse-check all Fish files without loading startup config
	@for f in fish/*.fish fish/conf.d/*.fish fish/functions/*.fish; do \
		[ -e "$$f" ] || continue; \
		fish --no-config --no-execute "$$f" || exit 1; \
	done

lint: lint-python lint-md lint-shell lint-fish ## Run all Python, Markdown, shell, and Fish linters

format: format-python format-md ## Format Python and Markdown files

test: ## Run the isolated Fish configuration and link-manager tests
	python3 -m unittest discover -s tests

scan-secrets: ## Scan git history and staged/working diffs with gitleaks
	@sh -c '. ./.githooks/_gitleaks.sh && require_gitleaks scan && "$$GITLEAKS" git --redact --no-banner . && "$$GITLEAKS" git --pre-commit --staged --redact --no-banner . && "$$GITLEAKS" git --pre-commit --redact --no-banner .'

check: lint test scan-secrets ## Run every gate (lint, tests, and secret scan)

link: ## Symlink active dotfiles topics (fish, git, gh, installed terminals)
	python3 scripts/link.py link $(LINK_ARGS) $(FORCE_ARG) $(DRY_RUN_ARG)

unlink: ## Remove managed symlinks and Fish loader block for active topics
	python3 scripts/link.py unlink $(LINK_ARGS) $(DRY_RUN_ARG)

link-status: ## Show link status across active and skipped dotfiles topics
	python3 scripts/link.py status $(LINK_ARGS)
