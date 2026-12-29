#!/usr/bin/env bash
# How much memory a planner uses, under hero_proc: after its start, after work, and after a rest.
#   memory.sh LABEL KEPT_AS ANSWERS_AS FILE PROGRAM [ARGS]
# KEPT_AS is its name in hero_proc, ANSWERS_AS the name of its socket. FILE is new, and taken away at the end.
#
# own:    memory that only this process has and that cannot be read back from a file. The number that counts.
# total:  RSS, what hero_proc shows. It has the program itself and the pages of the database in it.
# peak:   the highest total since the start.
set -euo pipefail
label=$1 kept=$2 answers=$3 file=$4; shift 4
compat=$(dirname "$0")/../target/compat
socket=$HOME/hero/var/sockets/local/$answers/rpc_bin.sock
rows=${ROWS:-4000} more=${MORE:-16000} rest=${REST:-15}

[ ! -S "$socket" ] || { echo "$answers runs already: stop it first"; exit 1; }
[ ! -e "$file" ] || { echo "$file is there already"; exit 1; }

end() {
  hero_proc -q service stop "$kept" || true
  hero_proc -q service remove "$kept" || true
  rm -f -- "$file" "$file-wal" "$file-shm"
}
trap end EXIT

mkdir -p "$(dirname "$file")"
hero_proc -q service add "$kept" --description "memory test of blood_planner, taken out after it"
hero_proc -q service add-job "$kept" server --exec "exec $*" --restart never
hero_proc -q service start "$kept"
for _ in $(seq 200); do [ -S "$socket" ] && break; sleep 0.05; done
[ -S "$socket" ] || { hero_proc service logs "$kept" -n 30; exit 1; }
pid=$(pgrep -xf -- "$*")

if [ "$(uname -s)" = Darwin ]; then
  # macOS has no /proc. `own` is its footprint: what Activity Monitor calls memory.
  look() {
    { footprint -f bytes "$pid"; echo "rss $(ps -o rss= -p "$pid")"; echo "threads $(( $(ps -M -p "$pid" | wc -l) - 1 ))"; } | awk -v what="$1" '
      $1 == "phys_footprint:" { own = $2 / 1024 } $1 == "phys_footprint_peak:" { peak = $2 / 1024 } $1 == "rss" { rss = $2 } $1 == "threads" { t = $2 }
      END { printf "  %-34s %7.1f %7.1f %7.1f %8d\n", what, own / 1024, rss / 1024, (peak > rss ? peak : rss) / 1024, t }
    '
  }
else
  look() {
    awk -v what="$1" '
      /^Rss:/ { rss = $2 } /^Private_Dirty:/ { own = $2 } /^Swap:/ { own += $2 } /^VmHWM:/ { peak = $2 } /^Threads:/ { t = $2 }
      END { printf "  %-34s %7.1f %7.1f %7.1f %8d\n", what, own / 1024, rss / 1024, (peak > rss ? peak : rss) / 1024, t }
    ' "/proc/$pid/smaps_rollup" "/proc/$pid/status"
  }
fi
# The client says what it did on stderr: only shown when it goes wrong.
ask() { local out; out=$("$compat" "$@" 2>&1) || { echo "$out" | tail -5; return 1; }; }

printf '%s, in MB\n  %-34s %7s %7s %7s %8s\n' "$label" "" own total peak threads
sleep 1;                              look "started, nothing asked"
ask run "$answers";                   look "after every step of the client"
ask fill "$answers" "$rows";          look "after $rows rows by 16 writers"
ask fill "$answers" "$more";          look "after $more more"
if ask large "$answers" > /dev/null; then look "after a call of 4 MB"; else echo "  (it refuses a call of 4 MB)"; fi
sleep "$rest";                        look "after $rest s of rest"
printf '  the database: %.1f MB\n' "$(cat "$file" "$file-wal" 2>/dev/null | wc -c | awk '{ print $1 / 1048576 }')"
