SHELL := /bin/sh

# Non-interactive callers (VS Code tasks, git hooks) may start without login PATH entries.
# Append user-local and package-manager bin directories without displacing caller precedence.
PKG_DIRS := /opt/local/bin /opt/homebrew/bin /usr/local/bin /home/linuxbrew/.linuxbrew/bin
empty :=
space := $(empty) $(empty)
PKG_FOUND := $(strip $(foreach d,$(PKG_DIRS),$(wildcard $(d))))
export PATH := $(if $(PATH),$(PATH):)$(HOME)/.local/bin$(if $(PKG_FOUND),:$(subst $(space),:,$(PKG_FOUND)))

# Ruff and Pyright come from the host's package manager (Homebrew or MacPorts
# on macOS, pacman on CachyOS). The tests use only the standard library, so
# there is no virtual environment to install them into.
PY_DIRS := scripts tests
SHELL_FILES := .githooks/_gitleaks.sh .githooks/pre-commit .githooks/pre-push \
	scripts/install-deps.sh scripts/lib/install-deps.sh scripts/preflight.sh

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

.PHONY: help system-deps preflight preflight-check bootstrap doctor md-tools format-md lint-md \
	lint-python format-python lint-shell lint-fish lint format test scan-secrets check \
	link unlink link-status

help: ## List every target
	@grep -E '^[a-zA-Z0-9_-]+:.*?## .*$$' $(MAKEFILE_LIST) \
	  | awk 'BEGIN {FS = ":.*?## "}; {printf "  \033[36m%-15s\033[0m %s\n", $$1, $$2}'

system-deps: ## Install missing system packages via Homebrew, MacPorts, or pacman
	bash scripts/install-deps.sh

preflight: ## Check and repair tools, Git hooks, Markdown tools, and dotfiles links (FORCE=1 backs up conflicts)
	bash scripts/preflight.sh $(FORCE_ARG)

preflight-check: ## Report machine and checkout readiness without making changes
	bash scripts/preflight.sh --check

bootstrap: preflight ## Set up a fresh clone or bring a stale machine into sync

doctor: ## Print PATH, Git hooks, and where each required tool resolves
	@echo "PATH=$(PATH)"
	@hooks=$$(git config --get core.hooksPath 2>/dev/null || true); \
	printf '  %-22s %s\n' "core.hooksPath" "$${hooks:-UNSET (run: git config core.hooksPath .githooks)}"
	@for c in fish python3 git gitleaks ruff pyright shellcheck node npm; do \
	  if ! p=$$(command -v $$c 2>/dev/null); then \
	    printf '  %-22s MISSING\n' "$$c"; \
	  elif version=$$("$$c" --version 2>&1); then \
	    v=$$(printf '%s\n' "$$version" | head -n 1); \
	    printf '  %-22s %s (%s)\n' "$$c" "$$p" "$$v"; \
	  else \
	    printf '  %-22s BROKEN (%s)\n%s\n' "$$c" "$$p" "$$version"; \
	  fi; \
	done
	@for m in prettier markdownlint-cli; do \
	  if [ -d "node_modules/$$m" ]; then \
	    printf '  %-22s node_modules\n' "$$m"; \
	  else \
	    printf '  %-22s MISSING (run: make md-tools)\n' "$$m"; \
	  fi; \
	done

node_modules/.package-lock.json: package.json package-lock.json
	@command -v npm >/dev/null 2>&1 || { \
		echo "npm not found: run 'make preflight' or 'make system-deps' first." >&2; exit 1; }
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
