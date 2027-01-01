#!/usr/bin/env python3
"""What window_test.py leaves out: lists of to-dos, the plan by state, sources of revenue, warnings, copies, templates, files,
repos, reports, links from outside, and what was deleted or typed and not saved. On the real planner of this Hero, in a window that is not on the screen.

    happ_test.py [HNAV] [FOLDER]     FOLDER: where pictures go

It opens the happ in this repo, not the one in the running program. Everything it makes starts with test_, and it takes that away again.
It looks at sharing, and never sends an invitation, makes an issue, or deletes all projects.
"""
import glob, http.client, json, os, shutil, socket, sys

from window_test import Ui, Window, happ

NAME, ME = "test_planner_more", f"test_more_{os.getpid()}"
DOWNLOADS, REPORTS = os.path.expanduser("~/Downloads"), os.path.expanduser("~/hero/var/hero_planner/reports/system")
# What the test put among the downloads.
SAVED = []
# What a row that came back may have different.
MOVES = ("sid", "created_at", "updated_at", "position")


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


def truth(w, what, why):
    """What the planner itself says, as soon as the window has sent it."""
    def look(): assert what(), why
    w.wait(look)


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
    w.drag("M1  Open the doors", "Done")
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
    cards(w)
    repos(w)
    # Read only: sharing.
    w.click("People")
    w.sees("On other Heroes", "Nobody on another Hero is in this project")
    files(w)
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


def cards(w):
    """The menu of a card; one that is deleted comes back with its steps, its links and its repo."""
    w.click("Board")
    w.click("Card")
    w.write("What is it about?", "Paint the door")
    w.write("Add a step", "Buy paint")
    w.ui("ui_key", keys=["Enter"])
    w.write("Find", "key")
    w.click("R1")
    w.click("Create")
    w.click("Actions for Paint the door")
    w.picture("card_menu")
    w.click("Move to Review")
    truth(w, lambda: [c["column"] for c in whole(ME)["cards"]] == ["Review"], "the card is not in Review")
    p = whole(ME)
    old, project = p["cards"][0], p["project"]["sid"]
    ask("code.code_link_set", data={"project_sid": project, "item_kind": "card", "item_sid": old["sid"], "repo": "test_no_such_repo", "path": "", "milestone": "", "issue": 0, "note": "test"})
    # The happ has to know of it too.
    w.click("Projects")
    w.click(ME)
    w.click("Board")
    w.click("Actions for Paint the door")
    w.click("Delete")
    truth(w, lambda: whole(ME)["cards"] == [] and whole(ME)["code_links"] == [], "the card is not deleted")
    w.click("Undo")
    w.sees("It is back", "Paint the door")
    def same():
        p = whole(ME)
        new = p["cards"][0]
        assert {k: v for k, v in new.items() if k not in MOVES} == {k: v for k, v in old.items() if k not in MOVES}, (old, new)
        assert [l for l in p["links"] if new["sid"] in (l["from_sid"], l["to_sid"])], "the card came back without its link"
        assert [c["item_sid"] for c in p["code_links"]] == [new["sid"]], "the card came back without its repo"
    w.wait(same)
    ask("code.code_link_delete", sid=whole(ME)["code_links"][0]["sid"])


def repos(w):
    """A repo is linked and unlinked. It need not be there: then it says so."""
    w.click("Projects")
    w.click(ME)
    w.click("Code")
    w.sees("No repo is linked")
    w.write("Name of the repo", "test_no_such_repo")
    w.write("What it does for the project", "the doors")
    w.click("Link", last=True)
    w.sees("The whole project · the doors", "Not reached")
    w.picture("repo")
    truth(w, lambda: [(c["repo"], c["item_kind"]) for c in whole(ME)["code_links"]] == [("test_no_such_repo", "project")], "the repo is not linked")
    w.click("Unlink test_no_such_repo")
    w.click("Unlink", last=True)
    w.sees("No repo is linked")
    truth(w, lambda: whole(ME)["code_links"] == [], "the repo is still linked")


def saved(w, *names):
    """The files with these names among the downloads, as soon as they are there."""
    def look():
        got = [f"{DOWNLOADS}/{n}" for n in names]
        for f in got: assert os.path.isfile(f) and os.path.getsize(f) > 0, f"{f} is not saved"
        return got
    return w.wait(look)


def files(w):
    """The report in each form, and the project as a file that is read in again."""
    w.click("Report")
    w.sees("Make files", "Money")
    w.click("Make files")
    w.wait(lambda: w.find("button", "PDF"), 90)
    w.picture("report")
    out = glob.glob(f"{REPORTS}/{ME}_*/weekly/out")[0]
    for label, end, starts in (("PDF", ".pdf", b"%PDF"), ("Word", ".docx", b"PK"), ("Ebook", ".html", b"<")):
        made = next(f for f in os.listdir(out) if f.endswith(end))
        before = set(os.listdir(DOWNLOADS))
        w.click(label)
        def came():
            new = [f for f in set(os.listdir(DOWNLOADS)) - before if f.endswith(end)]
            assert new, f"{made} is not saved"
            return new[0]
        new = f"{DOWNLOADS}/{w.wait(came)}"
        SAVED.append(new)
        assert open(new, "rb").read() == open(f"{out}/{made}", "rb").read() and open(new, "rb").read().startswith(starts), f"{new} is not the report"
    before = set(os.listdir(DOWNLOADS))
    w.click("Markdown")
    def text():
        new = [f for f in set(os.listdir(DOWNLOADS)) - before if f.startswith("weekly_report") and f.endswith(".md")]
        assert new, "the text of the report is not saved"
        return new[0]
    SAVED.append(f"{DOWNLOADS}/{w.wait(text)}")
    assert ME in open(SAVED[-1]).read()
    w.click("More")
    w.click("Save as a file")
    file = saved(w, f"{ME}.json")[0]
    SAVED.append(file)
    assert [c["title"] for c in json.load(open(file))["cards"]] == ["Paint the door"]
    w.click("Projects")
    w.click("From a file")
    w.write("Path of a file", file)
    w.click("Choose a file")
    w.sees(f"{ME}.json is read")
    w.write("Another name", f"{ME} again")
    w.click("Import")
    w.sees("The project is here")
    assert [c["title"] for c in whole(f"{ME} again")["cards"]] == ["Paint the door"]
    w.click("Projects")
    w.click(ME)


def linked(ui, hnav, w):
    """A link from another happ opens the item; one to what is gone says so. And the planner itself."""
    p = whole(ME)
    at = f"main?at_project={p['project']['sid']}&at_kind=requirement&at_item="
    for item, text in ((p["requirements"][0]["sid"], "Edit requirement"), ("zzzz", "It is no longer there")):
        ui("ui_stop", window=NAME)
        ui("ui_start", window=NAME, command=happ(hnav, NAME, at + item))
        w.sees(text)
        w.picture("linked")
        w.click("Cancel" if text.startswith("Edit") else "Close", last=True)
        w.lacks(text)
        w.sees("How it fits")
    w.click("This planner")
    w.sees("/local/hero_planner/mcp", "What it holds", "Milestones")
    w.click("Delete all projects")
    w.sees("Type Planner to go on")
    w.picture("planner")
    w.click("Cancel")
    w.lacks("Type Planner to go on")


def clean():
    for f in SAVED: os.remove(f)
    for d in glob.glob(f"{REPORTS}/{ME}_*"): shutil.rmtree(d)
    for p in mine(ask("project.project_list_full")): ask("project.project_remove", project_sid=p["sid"])
    for t in mine(ask("todo.todo_list_full"), "title"): ask("todo.todo_delete", sid=t["sid"])
    for l in mine(ask("todo.todo_list_list_full")): ask("todo.todo_list_delete", sid=l["sid"])


if __name__ == "__main__":
    hnav = sys.argv[1] if len(sys.argv) > 1 else os.path.expanduser("~/hero/bin/hnav")
    with Ui() as ui:
        ui("ui_start", window=NAME, command=happ(hnav, NAME))
        w = Window(ui, sys.argv[2] if len(sys.argv) > 2 else "")
        try:
            use(w)
            linked(ui, hnav, w)
        except BaseException:
            w.picture("failed")
            raise
        finally:
            ui("ui_stop", window=NAME)
            clean()
    print("ok: what else the planner happ does")
