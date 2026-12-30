#!/usr/bin/env python3
"""The repo in blood_foundry that the test links to: foundry_repo.py make | remove"""
import http.client, json, os, socket, sys

NAME = "test_planner_links"
SOCKETS = os.environ.get("PATH_SOCKETS") or os.path.expanduser("~/hero/var/sockets")


class Router(http.client.HTTPConnection):
    """hero_router by its socket, so no port has to be known."""
    def connect(self):
        self.sock = socket.socket(socket.AF_UNIX)
        self.sock.settimeout(20)
        self.sock.connect(f"{SOCKETS}/local/hero_router/rpc.sock")


def ask(domain, method, params):
    to = Router("hero_router")
    body = json.dumps({"jsonrpc": "2.0", "id": 1, "method": method, "params": params})
    to.request("POST", f"/local/blood_foundry/api/{domain}/rpc", body, {"Content-Type": "application/json"})
    answer = json.loads(to.getresponse().read())
    if "result" not in answer: sys.exit(f"blood_foundry, {method}: {answer.get('error')}")
    return answer["result"]


def remove():
    if any(r["name"] == NAME for r in ask("server", "server_list_repositories", {})):
        ask("server", "server_delete_repository", {"repo_name": NAME})


remove()
if sys.argv[1:] == ["make"]:
    ask("server", "server_create_repository", {"req": {"name": NAME, "description": "test of blood_planner, taken out after it"}})
    ask("repo", "repo_write_file", {"req": {"repo_name": NAME, "path": "readme.md", "content": "# A file to link to\n", "encoding": "utf-8"}})
