#!/usr/bin/env python3
"""What the planner happ does and the native window does not: lists of to-dos, the plan by state, sources of revenue,
warnings, copies, templates, files, and what was typed and not saved. On the real planner of this Hero, in a window that is not on the screen.

    happ_test.py [HNAV] [FOLDER]     FOLDER: where pictures go

It opens the happ in this repo, not the one in the running program. Everything it makes starts with test_, and it takes that away again.
It looks at sharing and at repos, and never sends an invitation or makes an issue.
"""
import http.client, json, os, re, socket, sys, time

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, (os.environ.get("BLOOD_LIB") or os.path.expanduser("~/hero/code/blood_lib")) + "/testing")
from blood_ui import Ui

NAME, ME = "test_planner_more", f"test_more_{os.getpid()}"


class Router(http.client.HTTPConnection):
    def connect(self):
        self.sock = socket.socket(socket.AF_UNIX)
        self.sock.settimeout(8)
        self.sock.connect(os.path.expanduser("~/hero/var/sockets/local/hero_router/rpc.sock"))


def ask(call, **params):
    domain, method = call.split(".")
    c = Router("local")
    c.request("POST", f"/local/hero_planner/api/{domain}/rpc", json.dumps({"jsonrpc": "2.0", "id": 1, "method": method, "params": params}), {"Content-Type": "application/json"})
    a = json.loads(c.getresponse().read())
    assert "error" not in a, a
    return a["result"]


def mine(rows, name="name"): return [r for r in rows if r[name].startswith(ME)]
def whole(name): return json.loads(ask("project.project_export", project_sid=next(p["sid"] for p in ask("project.project_list_full") if p["name"] == name)))


class Window:
    def __init__(self, ui, pictures): self.ui, self.pictures = ui, pictures

    def all(self): return self.ui("ui_elements")

    def until(self, what, seconds=6):
        end = time.time() + seconds
        while True:
            try: return what()
            except (AssertionError, IndexError, StopIteration):
                if time.time() > end: raise
                time.sleep(0.05)

    def find(self, label, role="button", last=False):
        def look():
            hits = re.findall(rf'^(\w+)\s+{role} "(?:" = ")?{re.escape(label)}.*?  at (-?\d+),(-?\d+) ', self.all(), re.M)
            assert hits, f"no {role} {label!r} in\n{self.all()}"
            return hits[-1 if last else 0]
        return self.until(look)

    def click(self, label, role="button", last=False): self.ui("ui_click", on=self.find(label, role, last)[0])

    def write(self, label, text):
        self.click(label, "text field")
        self.ui("ui_type", text=text)

    def sees(self, *texts):
        def look():
            for t in texts: assert t in self.all(), f"{t!r} is not in\n{self.all()}"
        self.until(look)

    def lacks(self, text):
        def look(): assert text not in self.all(), f"{text!r} is still there"
        self.until(look)

    def picture(self, name):
        if self.pictures: open(f"{self.pictures}/more_{name}.png", "wb").write(self.ui.picture("ui_screenshot"))


def truth(w, what, why):
    """What the planner itself says, as soon as the window has sent it."""
    def look(): assert what(), why
    w.until(look)


def use(w):
    w.sees("New project")
    # A list of to-dos, and a to-do in it, that goes and comes back in its list.
    w.click("To-dos")
    w.click("New list")
    w.write("Name", f"{ME} list")
    w.click("Create")
    w.sees(f"{ME} list")
    w.write("What has to be done?", f"{ME} todo")
    w.ui("ui_key", keys=["Enter"])
    w.sees(f"{ME} list  1")
    kept = mine(ask("todo.todo_list_list_full"))[0]["sid"]
    truth(w, lambda: mine(ask("todo.todo_list_full"), "title")[0]["todo_list_sid"] == kept, "the to-do is not in the list")
    w.click(f"Remove {ME} todo")
    w.sees("is deleted")
    w.click("Undo")
    w.lacks("is deleted")
    truth(w, lambda: mine(ask("todo.todo_list_full"), "title")[0]["todo_list_sid"] == kept, "the to-do came back outside its list")
    w.picture("lists")
    # A project: what is typed and not saved can come back.
    w.click("Projects")
    w.click("New project")
    w.write("Name", ME)
    w.click("Cancel")
    w.sees("What you changed is not saved")
    w.click("Undo")
    w.sees("New project", ME)
    w.click("Create")
    w.sees("Backlog")
    # When it warns, and the other fields stay as they were.
    w.click("Edit project")
    w.click("When does it warn?")
    w.picture("warn")
    w.click("Days before a date", "text field")
    w.ui("ui_key", keys=["cmd+a"])
    w.ui("ui_type", text="21")
    w.click("Save")
    truth(w, lambda: whole(ME)["project"]["thresholds"]["due_soon_days"] == 21, "the warning is not kept")
    # A milestone goes to another state with the mouse; the rest of it stays.
    w.click("Plan", last=True)
    w.click("First milestone")
    w.write("What is it about?", "Open the doors")
    w.write("None", "5,000")
    w.click("Create")
    w.sees("M1  Open the doors")
    w.click("By state")
    _, x, y = w.find("M1  Open the doors")
    _, to, _ = w.find("Done", "text")
    w.ui("ui_drag", x=int(x) + 40, y=int(y) + 30, to_x=int(to) + 60, to_y=int(y) + 30)
    truth(w, lambda: [(m["state"], m["budget"]) for m in whole(ME)["milestones"]] == [("done", 5000.0)], "the milestone is not done, or lost its budget")
    w.picture("stages")
    w.click("Over time")
    w.sees("Today, ")
    w.click("List")
    w.click("Requirement")
    w.write("What is it about?", "There is a key")
    w.click("Open", "button", last=True)
    w.click("Met", "list item")
    w.click("Create")
    truth(w, lambda: [(r["state"], r["kind"]) for r in whole(ME)["requirements"]] == [("met", "function")], "the requirement is not met")
    w.click("How it fits")
    w.sees("From purpose to code", "2 things")
    w.picture("chain")
    # A source of revenue.
    w.click("Money")
    w.click("Source")
    w.write("Name", "Tickets")
    w.write("0", "3000")
    w.click("Create")
    w.sees("Tickets", "0 of 3,000 EUR")
    w.picture("source")
    # Read only: sharing, repos and the report.
    w.click("People")
    w.sees("On other Heroes", "Nobody on another Hero is in this project")
    w.click("Code")
    w.sees("No repo is linked")
    w.click("Report")
    w.sees("Make files", "Money")
    w.picture("report")
    # A template of it, and a project from a file.
    w.click("More")
    w.click("Make a template of it")
    w.click("Make it")
    w.sees("Template")
    truth(w, lambda: whole(f"{ME} template")["project"]["template"], "it is no template")
    w.click("Projects")
    w.sees("Templates", f"{ME} template")
    w.click("From a file")
    w.write("Paste it here", json.dumps({"project": {"name": f"{ME} file"}}))
    w.click("Import")
    truth(w, lambda: whole(f"{ME} file"), "the file is not a project")
    w.sees("No description yet")
    faults = w.ui("ui_check")
    print(faults)


def clean():
    for p in mine(ask("project.project_list_full")): ask("project.project_remove", project_sid=p["sid"])
    for t in mine(ask("todo.todo_list_full"), "title"): ask("todo.todo_delete", sid=t["sid"])
    for l in mine(ask("todo.todo_list_list_full")): ask("todo.todo_list_delete", sid=l["sid"])


if __name__ == "__main__":
    hnav = os.path.abspath(sys.argv[1]) if len(sys.argv) > 1 else os.path.expanduser("~/hero/bin/hnav")
    with Ui() as ui:
        ui("ui_start", window=NAME, command=[hnav, "--app", f"{ROOT}/services/hero_planner/happs2/planner", "--debug", NAME])
        w = Window(ui, sys.argv[2] if len(sys.argv) > 2 else "")
        try: use(w)
        except BaseException:
            w.picture("failed")
            raise
        finally:
            ui("ui_stop", window=NAME)
            clean()
    print("ok: the planner happ does what the old one did")
