# blood_planner: the service hero_planner, in the place of the one in Rust
# The programs are hplanner_ui (the window, ui/) and hplanner (the service, which answers as hero_planner).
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

happ-test: ## What the happ does and the window does not, on the real server, off the screen. PICTURES=<folder> keeps what it saw
	@$(MAKE) --no-print-directory -C $(BLOOD_LIB) build-mcp
	@integration_test/happ_test.py $(BIN)/hnav $(PICTURES)

##@ The planner in a window (ui/)
UI_HOME ?= $(HOME)/.local/blood-ui
.PHONY: app app-run app-test install-app test-app-harness ui-qa
app: libs ## The window, in target/hplanner_ui
	@mkdir -p target
	@$(BLOOD_LIB)/scripts/build_window.py planner_ui.main target/hplanner_ui.new && mv -f target/hplanner_ui.new target/hplanner_ui

install-app: app ## Build the window and put it in ~/hero/bin, as hplanner_ui
	@mkdir -p $(BIN) && cp target/hplanner_ui $(BIN)/hplanner_ui.new && mv -f $(BIN)/hplanner_ui.new $(BIN)/hplanner_ui

# `make install` puts both there: the recipe in the Makefile does hplanner.
install: install-app

app-run: app ## Build it and open it. The server must run: make run
	@target/hplanner_ui

test-app-harness: app ## Run hostless UI harness & effect tests in staged window workspace
	@cd target/window-$$(sed -n 's/.*toolchain: "\([^"]*\)".*/\1/p' workspace.blood) && BLOOD_CC="$(BLOOD_CC)" $(BLOOD) test --guard ui

ui-qa: app ## Capture light and dark Planner QA PNGs and loading strip and validate each PNG
	@mkdir -p target/snaps
	@scenes="$$($(wildcard $(UI_HOME)/bin/ui-run) target/hplanner_ui --list-scenes)"; \
	for s in home_empty home_loading home_populated home_error project_board todos_list; do \
	  echo "$$scenes" | grep -qx "$$s" || { echo "Missing scene: $$s" >&2; exit 1; }; \
	done
	@for s in home_empty home_loading home_populated home_error project_board todos_list; do \
	  for th in light dark; do \
	    $(wildcard $(UI_HOME)/bin/ui-run) target/hplanner_ui --scene $$s --theme $$th --size 1280x820 --motion instant --snap target/snaps/$${s}_$${th}.png || exit 1; \
	  done; \
	done
	@$(wildcard $(UI_HOME)/bin/ui-run) target/hplanner_ui --scene home_loading --theme light --size 1280x820 --frames 24 --strip target/snaps/home_loading_light_strip.png
	@$(wildcard $(UI_HOME)/bin/ui-run) target/hplanner_ui --scene home_loading --theme dark --size 1280x820 --frames 24 --strip target/snaps/home_loading_dark_strip.png
	@python3 -c 'import pathlib, struct; files = [f"target/snaps/{s}_{t}.png" for s in ("home_empty","home_loading","home_populated","home_error","project_board","todos_list") for t in ("light","dark")] + ["target/snaps/home_loading_light_strip.png", "target/snaps/home_loading_dark_strip.png"]; bad = [f for f in files if not pathlib.Path(f).read_bytes().startswith(b"\x89PNG\r\n\x1a\n") or len(pathlib.Path(f).read_bytes()) <= 2048 or struct.unpack(">II", pathlib.Path(f).read_bytes()[16:24])[0] < 1280]; assert not bad, f"invalid pngs: {bad}"; print(f"OK: verified {len(files)} PNG captures in target/snaps/")'

app-test: app ## The main work in the window, on the real server, off the screen. PICTURES=<folder> keeps what it saw
	@$(MAKE) --no-print-directory -C $(BLOOD_LIB) build-mcp
	@ui/test/window_test.py target/hplanner_ui $(PICTURES)

##@ Documentation
HDOCS ?= $(if $(wildcard $(BIN)/hdocs),$(BIN)/hdocs,hdocs)
.PHONY: docs-check docs-build
docs-check: ## Check manual page order and link/name hygiene
	@$(HDOCS) check docs/blood_planner_manual

docs-build: ## Build Blood Planner Manual (PDF and ebook) in strict mode
	@$(HDOCS) build docs/blood_planner_manual --strict
