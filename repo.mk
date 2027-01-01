# blood_planner: the service hero_planner, in the place of the one in Rust
# The program is hplanner (the service, which answers as hero_planner); its screens are the happ in services/hero_planner/happs2.
NAME     = hplanner
CONTRACT = hero_planner
INTEGRATION_CMD = $(MAKE) --no-print-directory -C integration_test
COMPAT_CMD      = $(MAKE) --no-print-directory -C compatibility_test

##@ blood_planner
.PHONY: tools memory contract happ-test
tools: gen ## The programs of the tests, in target/: the checker of a file, and the client
	@$(BLOOD) build --dev planner.check.main -o target/planner_check
	@$(BLOOD) build --dev compat.main -o target/compat

memory: release tools ## How much memory it uses under hero_proc, beside the Rust one
	@$(MAKE) --no-print-directory -C integration_test memory

contract: ## Copy the contract again from ../hero_planner, but for guest, peers and happs2, which are ours, and happs, which leaves. Commit it by itself
	@rsync -a --delete --exclude=/oschemas/guest --exclude=/oschemas/peers --exclude=/happs2 --exclude=/happs ../hero_planner/services/hero_planner/ services/hero_planner/
	@git status --short services

happ-test: ## The planner happ, used from start to end, on the real server, off the screen. PICTURES=<folder> keeps what it saw
	@$(MAKE) --no-print-directory -C $(BLOOD_LIB) build-mcp
	@integration_test/window_test.py $(BIN)/hnav $(PICTURES)
	@integration_test/happ_test.py $(BIN)/hnav $(PICTURES)

##@ Documentation
HDOCS ?= $(if $(wildcard $(BIN)/hdocs),$(BIN)/hdocs,hdocs)
.PHONY: docs-check docs-build
docs-check: ## Check manual page order and link/name hygiene
	@$(HDOCS) check docs/blood_planner_manual

docs-build: ## Build Blood Planner Manual (PDF and ebook) in strict mode
	@$(HDOCS) build docs/blood_planner_manual --strict
