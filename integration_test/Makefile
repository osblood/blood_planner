# The Blood planner as a real service: hero_proc runs it, hero_router says who calls, and a client in
# Blood asks everything. `make` runs all of it; README.md says what each part shows.
# The make of macOS (3.81) knows no .SHELLFLAGS and no .ONESHELL: the options are here, and in what must be
# one shell every line ends with a backslash.
SHELL := /usr/bin/env bash -eu -o pipefail
BIN := $(abspath ../target)
CARGO_DIR := $(shell lab builder target-dir)
JUDGE := $(CARGO_DIR)/release/planner_judge
SERVICE := test_hero_planner_blood
DATA := $(HOME)/hero/var/$(SERVICE)
SOCKET := $(HOME)/hero/var/sockets/local/$(SERVICE)/rpc_bin.sock
# Every run has a file of its own.
NR := $(shell date +%Y%m%d_%H%M%S)
FILE := $(DATA)/$(NR)_integration.sqlite
SERVER := $(BIN)/hplanner_server --server $(SERVICE) $(FILE)
ROWS ?= 4000
export ROWS

.PHONY: all build run memory start stop logs
all: ## everything, on a release build
	@$(MAKE) --no-print-directory build
	$(MAKE) --no-print-directory run

build:
	@$(MAKE) --no-print-directory -C .. release tools

start: ## put the server under hero_proc and wait until it answers
	@mkdir -p $(DATA)
	hero_proc -q service add $(SERVICE) --description "test of blood_planner, taken out after it"
	hero_proc -q service add-job $(SERVICE) server --exec "exec $(SERVER)" --restart on-failure --restart-delay 100
	hero_proc -q service start $(SERVICE)
	for i in $$(seq 100); do [ -S $(SOCKET) ] && break; sleep 0.05; done
	[ -S $(SOCKET) ] || { hero_proc service logs $(SERVICE) -n 30; exit 1; }

stop: ## stop it and take it out of hero_proc
	@if hero_proc service status $(SERVICE) > /dev/null 2>&1; then \
		hero_proc -q service stop $(SERVICE); \
		hero_proc -q service remove $(SERVICE); \
	fi

logs: ## what it printed
	@hero_proc service logs $(SERVICE) -n 50

run: ## start, every step, many writers, a killed server, a checked file, stop
	@trap '$(MAKE) -s stop' EXIT; \
	t0=$$(date +%s%N); \
	took() { local t=$$(date +%s%N); echo "   $$1: $$(( (t - t0) / 1000000 )) ms"; t0=$$t; }; \
	echo "1. hero_proc starts the server"; \
	$(MAKE) -s start NR=$(NR); took "started"; \
	echo "2. every step of the client"; \
	$(BIN)/compat run $(SERVICE) > ../target/integration.txt || { grep WRONG ../target/integration.txt; exit 1; }; \
	took "steps"; \
	$(BIN)/compat large $(SERVICE); took "a large call"; \
	$(BIN)/compat meta $(SERVICE); took "its metadata"; \
	echo "   what needs Foundry and hero_doc_generator"; \
	P=; if [ -S $(HOME)/hero/var/sockets/local/hero_planner/rpc_bin.sock ]; then P=hero_planner; fi; \
	good=0; R=$$($(BIN)/compat others $(SERVICE) $$P) || good=1; \
	case "$$R" in $(HOME)/hero/var/blood_planner/reports/system/test_others_*) rm -r -- "$$R";; *) echo "no folder of the test: $$R"; exit 1;; esac; \
	[ $$good = 0 ]; \
	took "the other services"; \
	echo "   sharing with another Hero"; \
	$(BIN)/compat sharing $(SERVICE); took "sharing"; \
	echo "3. $(ROWS) rows by many writers"; \
	$(BIN)/compat fill $(SERVICE) $(ROWS); took "rows"; \
	echo "4. the server is killed while it writes, and hero_proc starts it again"; \
	( sleep 2; kill -9 $$(pgrep -xf -- "$(SERVER)") ) & \
	$(BIN)/compat crash $(SERVICE); took "killed and back"; \
	echo "5. the file"; \
	$(MAKE) -s stop; \
	[ ! -e $(SOCKET) ] || { echo "the server did not stop by itself: its socket is still there"; exit 1; }; \
	took "stopped"; \
	$(BIN)/planner_check $(FILE); took "checked by Blood"; \
	if [ -x $(JUDGE) ]; then $(JUDGE) check $(FILE); took "checked by the SQLite of C"; fi

# Both at the same time: memory is counted here, not speed. The Rust one when `make` in
# ../compatibility_test has built it; it has the name of the real planner, so none may run here.
memory: ## how much memory it uses, and the Rust planner with the same work
	@F=$(DATA)/$(NR)_memory; \
	if [ -x $(JUDGE) ]; then \
		./memory.sh "Rust planner" test_hero_planner_rust hero_planner $${F}_rust.sqlite $(JUDGE) $${F}_rust.sqlite > ../target/memory_rust.txt 2>&1 & rust=$$!; \
	fi; \
	good=0; \
	./memory.sh "Blood planner" $(SERVICE) $(SERVICE) $${F}_blood.sqlite $(BIN)/hplanner_server --server $(SERVICE) $${F}_blood.sqlite || good=1; \
	if [ -n "$${rust:-}" ]; then wait $$rust || good=1; cat ../target/memory_rust.txt; fi; \
	exit $$good
