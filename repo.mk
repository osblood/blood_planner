# blood_planner: the contract is that of hero_planner, the service has a name of its own
# The programs are hplanner (the window) and hplanner_server (the service, which keeps the name blood_planner).
NAME     = hplanner_server
CONTRACT = hero_planner
INTEGRATION_CMD = $(MAKE) --no-print-directory -C integration_test
COMPAT_CMD      = $(MAKE) --no-print-directory -C compatibility_test

##@ blood_planner
.PHONY: tools memory contract
tools: gen ## The programs of the tests, in target/: the checker of a file, and the client
	@$(BLOOD) build --dev planner.check.main -o target/planner_check
	@$(BLOOD) build --dev compat.main -o target/compat

memory: release tools ## How much memory it uses under hero_proc, beside the Rust one
	@$(MAKE) --no-print-directory -C integration_test memory

contract: ## Copy the contract again from ../hero_planner, but for guest, peers and happs2, which are ours. Commit it by itself
	@rsync -a --delete --exclude=/oschemas/guest --exclude=/oschemas/peers --exclude=/happs2 ../hero_planner/services/hero_planner/ services/hero_planner/
	@git status --short services

##@ The planner in a window (desktop/)
.PHONY: app app-run app-test install-app
app: libs ## The window, in target/planner_app
	@mkdir -p target
	@$(BLOOD) build planner_app.main -o target/planner_app.new && mv -f target/planner_app.new target/planner_app

install-app: app ## Build the window and put it in ~/hero/bin, as hplanner
	@mkdir -p $(BIN) && cp target/planner_app $(BIN)/hplanner.new && mv -f $(BIN)/hplanner.new $(BIN)/hplanner

# `make install` puts both there: the recipe in the Makefile does hplanner_server.
install: install-app

app-run: app ## Build it and open it. The server must run: make run
	@target/planner_app

app-test: app ## The main work in the window, on the real server, off the screen. PICTURES=<folder> keeps what it saw
	@$(MAKE) --no-print-directory -C $(BLOOD_LIB) build-mcp
	@desktop/test/window_test.py target/planner_app $(PICTURES)
