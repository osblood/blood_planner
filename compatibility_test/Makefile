# The server in Blood, asked by a client in Rust and by one in Blood, and its file looked at by the SQLite of C.
# `make` runs all of it; README.md says what is compared and why.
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
# Every run has files of its own, so each server starts with nothing.
NR := $(shell date +%Y%m%d_%H%M%S)

.PHONY: all build build-meta run files meta stop
all: ## everything
	@$(MAKE) --no-print-directory build
	$(MAKE) --no-print-directory run
	$(MAKE) --no-print-directory files
	$(MAKE) --no-print-directory meta

build: ## the Blood programs, the Rust client, and the checker of a file
	@$(MAKE) --no-print-directory -C .. build tools
	(cd judge && CARGO_TARGET_DIR=$(CARGO_DIR) cargo build --release -q)
	(cd rust && CARGO_TARGET_DIR=$(CARGO_DIR) cargo build --release -q)
	$(MAKE) --no-print-directory build-meta

build-meta:
	@cd $(OSCHEMA_REPO)/compatibility_test/meta && CARGO_TARGET_DIR=$(CARGO_DIR) cargo build --release -q

# $(call serve,file): the server on that file, and wait until it answers.
define serve
$(BIN)/blood_planner --server $(BLOOD_NAME) $(1) > $(OUT)/blood.log 2>&1 & \
echo $$! > $(OUT)/blood_planner.pid; \
for i in $$(seq 100); do [ -S $(SOCKETS)/$(BLOOD_NAME)/rpc_bin.sock ] && break; sleep 0.1; done;
endef

# Every step by both clients. Each gets a new store, so the sids are the same.
run: ## 2 clients, 150 steps each
	@mkdir -p $(OUT) $(DATA); trap '$(MAKE) -s stop' EXIT; \
	$(call serve,$(DATA)/$(NR)_a_blood.sqlite) \
	$(RUST)/planner_test blood fresh > $(OUT)/rust-client; \
	$(MAKE) -s stop; \
	$(call serve,$(DATA)/$(NR)_b_blood.sqlite) \
	$(BIN)/compat run $(BLOOD_NAME) fresh > $(OUT)/blood-client; \
	echo "Blood client against Rust client, one after the other:"; \
	$(BIN)/compat same $(OUT)/rust-client $(OUT)/blood-client "shop months"

# The server makes a store. Started again on that file, it must read the same, and write in it.
files: ## the store: whole, and the same after a restart
	@mkdir -p $(OUT) $(DATA); trap '$(MAKE) -s stop' EXIT; \
	B=$(DATA)/$(NR)_c_blood.sqlite; \
	$(call serve,$$B) \
	$(BIN)/compat leave $(BLOOD_NAME); \
	$(BIN)/compat exports $(BLOOD_NAME) > $(OUT)/file_before; \
	$(MAKE) -s stop; \
	$(RUST)/planner_judge $$B; $(BIN)/planner_check $$B; \
	$(call serve,$$B) \
	$(BIN)/compat exports $(BLOOD_NAME) > $(OUT)/file_after; \
	$(BIN)/compat leave $(BLOOD_NAME); \
	$(MAKE) -s stop; \
	$(RUST)/planner_judge $$B; $(BIN)/planner_check $$B; \
	$(BIN)/compat same $(OUT)/file_before $(OUT)/file_after

# No server is needed. The Rust side is the checker of blood_oschema, which also tests the other schemas.
meta: build-meta ## what is in the program, and the OpenRPC documents: the same as from Rust, word for word
	@mkdir -p $(OUT)
	$(OSCHEMA_REPO)/target/bin/oschema docs ../services/hero_planner/oschemas hero_planner > $(OUT)/docs.json
	$(RUST)/meta_test docs ../services/hero_planner/oschemas hero_planner $(OUT)/docs.json
	$(RUST)/meta_test program $(BIN)/blood_planner ../services/hero_planner

# By the process id that `serve` wrote down, and only when it is still that program.
stop: ## stop the server
	@p=$$(cat $(OUT)/blood_planner.pid 2> /dev/null || echo 0); \
	mine() { [ "$$(ps -o comm= -p $$p 2> /dev/null | sed 's|.*/||')" = "blood_planner" ]; }; \
	if mine; then kill $$p; fi; \
	for i in $$(seq 100); do mine || break; sleep 0.1; done; \
	if mine; then echo "blood_planner does not stop"; exit 1; fi; \
	for i in $$(seq 50); do [ -S $(SOCKETS)/$(BLOOD_NAME)/rpc_bin.sock ] || break; sleep 0.1; done
