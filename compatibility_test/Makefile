# Blood against Rust. `make` runs all of it; README.md says what is compared and why.
# The make of macOS (3.81) knows no .SHELLFLAGS and no .ONESHELL: the options are here, and in what must be
# one shell every line ends with a backslash.
SHELL := /usr/bin/env bash -eu -o pipefail
BIN := $(abspath ../target)
OUT := ../target/compat_out
OSCHEMA_REPO := $(abspath ../../blood_oschema)
CARGO_DIR := $(shell lab builder target-dir)
RUST := $(CARGO_DIR)/release
DATA := $(HOME)/hero/var/test_hero_planner_blood
SOCKETS := $(HOME)/hero/var/sockets/local
BLOOD_NAME := test_hero_planner_blood
RUST_NAME := hero_planner
# Every run has files of its own, so each server starts with nothing.
NR := $(shell date +%Y%m%d_%H%M%S)

.PHONY: all build build-meta run files meta stop
all: ## everything
	@$(MAKE) --no-print-directory build
	$(MAKE) --no-print-directory run
	$(MAKE) --no-print-directory files
	$(MAKE) --no-print-directory meta

build: ## the Blood programs, the Rust client, and the real Rust planner as judge
	@$(MAKE) --no-print-directory -C .. build tools
	cp ../../hero_planner/hero_repo.toml judge/hero_repo.toml
	(cd judge && CARGO_TARGET_DIR=$(CARGO_DIR) cargo build --release -q)
	(cd rust && CARGO_TARGET_DIR=$(CARGO_DIR) cargo build --release -q)
	$(MAKE) --no-print-directory build-meta

build-meta:
	@cd $(OSCHEMA_REPO)/compatibility_test/meta && CARGO_TARGET_DIR=$(CARGO_DIR) cargo build --release -q

# $(call serve,blood file,rust file): both servers, each on its file, and wait until they answer.
# `hero_planner` is the name of the real planner, so none may run on this Hero at the same time.
define serve
if [ -S $(SOCKETS)/$(RUST_NAME)/rpc_bin.sock ]; then echo "a hero_planner runs on this Hero: stop it first"; exit 1; fi; \
$(BIN)/blood_planner --server $(BLOOD_NAME) $(1) > $(OUT)/blood.log 2>&1 & \
echo $$! > $(OUT)/blood_planner.pid; \
$(RUST)/planner_judge $(2) > $(OUT)/rust.log 2>&1 & \
echo $$! > $(OUT)/planner_judge.pid; \
for i in $$(seq 100); do [ -S $(SOCKETS)/$(BLOOD_NAME)/rpc_bin.sock ] && [ -S $(SOCKETS)/$(RUST_NAME)/rpc_bin.sock ] && break; sleep 0.1; done;
endef

# Every step by both clients on both servers. The two servers are asked at the same moment, since some
# answers depend on the time; each client gets new stores, so the sids are the same.
run: ## 2 clients x 2 servers, 150 steps each
	@mkdir -p $(OUT) $(DATA); trap '$(MAKE) -s stop' EXIT; \
	$(call serve,$(DATA)/$(NR)_a_blood.sqlite,$(DATA)/$(NR)_a_rust.sqlite) \
	$(RUST)/planner_test rust fresh > $(OUT)/rust-client_rust-server & a=$$!; \
	$(RUST)/planner_test blood fresh > $(OUT)/rust-client_blood-server & b=$$!; \
	wait $$a; wait $$b; \
	$(MAKE) -s stop; \
	$(call serve,$(DATA)/$(NR)_b_blood.sqlite,$(DATA)/$(NR)_b_rust.sqlite) \
	$(BIN)/compat run $(RUST_NAME) fresh > $(OUT)/blood-client_rust-server & a=$$!; \
	$(BIN)/compat run $(BLOOD_NAME) fresh > $(OUT)/blood-client_blood-server & b=$$!; \
	wait $$a; wait $$b; \
	echo "Blood server against Rust server, asked at the same moment:"; \
	$(BIN)/compat same $(OUT)/rust-client_rust-server $(OUT)/rust-client_blood-server "shop months"; \
	$(BIN)/compat same $(OUT)/blood-client_rust-server $(OUT)/blood-client_blood-server "shop months"; \
	echo "Blood client against Rust client, one after the other:"; \
	$(BIN)/compat same $(OUT)/rust-client_rust-server $(OUT)/blood-client_rust-server "shop months"

# Each server makes a store. Then they change files, and each must read of the other's what its maker
# did, and write in it.
files: ## the store of one, read and written by the other
	@mkdir -p $(OUT) $(DATA); trap '$(MAKE) -s stop' EXIT; \
	B=$(DATA)/$(NR)_c_blood.sqlite; R=$(DATA)/$(NR)_c_rust.sqlite; \
	$(call serve,$$B,$$R) \
	$(BIN)/compat leave $(BLOOD_NAME); $(BIN)/compat leave $(RUST_NAME); \
	$(BIN)/compat exports $(BLOOD_NAME) > $(OUT)/file-of-blood_read-by-blood; \
	$(BIN)/compat exports $(RUST_NAME) > $(OUT)/file-of-rust_read-by-rust; \
	$(MAKE) -s stop; \
	$(RUST)/planner_judge check $$B; \
	$(BIN)/planner_check $$B; $(BIN)/planner_check $$R; \
	$(call serve,$$R,$$B) \
	$(BIN)/compat exports $(BLOOD_NAME) > $(OUT)/file-of-rust_read-by-blood; \
	$(BIN)/compat exports $(RUST_NAME) > $(OUT)/file-of-blood_read-by-rust; \
	$(BIN)/compat leave $(BLOOD_NAME); $(BIN)/compat leave $(RUST_NAME); \
	$(MAKE) -s stop; \
	$(RUST)/planner_judge check $$B; $(RUST)/planner_judge check $$R; \
	$(BIN)/planner_check $$B; $(BIN)/planner_check $$R; \
	$(BIN)/compat same $(OUT)/file-of-blood_read-by-blood $(OUT)/file-of-blood_read-by-rust; \
	$(BIN)/compat same $(OUT)/file-of-rust_read-by-rust $(OUT)/file-of-rust_read-by-blood

# No server is needed. The Rust side is the checker of blood_oschema, which also tests the other schemas.
meta: build-meta ## what is in the program, and the OpenRPC documents: the same as from Rust, word for word
	@mkdir -p $(OUT)
	$(OSCHEMA_REPO)/target/bin/oschema docs ../services/hero_planner/oschemas hero_planner > $(OUT)/docs.json
	$(RUST)/meta_test docs ../services/hero_planner/oschemas hero_planner $(OUT)/docs.json
	$(RUST)/meta_test program $(BIN)/blood_planner ../services/hero_planner

# By the process ids that `serve` wrote down, and only when it is still that program.
stop: ## stop both servers
	@for x in blood_planner planner_judge; do \
		p=$$(cat $(OUT)/$$x.pid 2> /dev/null || echo 0); \
		mine() { [ "$$(ps -o comm= -p $$p 2> /dev/null | sed 's|.*/||')" = "$$x" ]; }; \
		if mine; then kill $$p; fi; \
		for i in $$(seq 100); do mine || break; sleep 0.1; done; \
		if mine; then echo "$$x does not stop"; exit 1; fi; \
	done; \
	for i in $$(seq 50); do [ -S $(SOCKETS)/$(BLOOD_NAME)/rpc_bin.sock ] || [ -S $(SOCKETS)/$(RUST_NAME)/rpc_bin.sock ] || break; sleep 0.1; done
