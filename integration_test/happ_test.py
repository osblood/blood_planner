#!/usr/bin/env python3
"""What window_test.py leaves out: lists of to-dos, the plan by state, sources of revenue, warnings, copies, templates, files,
repos, reports, links from outside, and what was deleted or typed and not saved. On the real planner of this Hero, in a window that is not on the screen.

    happ_test.py [HNAV] [FOLDER]     FOLDER: where pictures go

It opens the happ in this repo, not the one in the running program. Everything it makes starts with test_, and it takes that away again.
It looks at sharing, and never sends an invitation, makes an issue, or deletes all projects.
"""
import glob, http.client, json, os, shutil, socket, sys, time

from window_test import Ui, Window, happ

NAME, ME = "test_planner_more", f"test_more_{os.getpid()}"
DOWNLOADS, REPORTS = os.path.expanduser("~/Downloads"), os.path.expanduser("~/hero/var/hero_planner/reports/system")
# What the test put among the downloads.
SAVED = []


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
    # A project: what is typed and not saved is not lost by a press.
    w.click("Projects")
    w.click("New project")
    w.write("Name", ME)
    w.click("Cancel")
    w.sees("The project is not saved")
    w.click("Cancel", last=True)
    w.lacks("The project is not saved")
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
    from_template(w)
    w.click("Projects")
    w.click("From a file")
    w.write("Paste it here", json.dumps({"project": {"name": f"{ME} file"}}))
    w.click("Import")
    truth(w, lambda: whole(f"{ME} file"), "the file is not a project")
    w.sees("No description yet")
    faults = w.ui("ui_check")
    print(faults)


def cards(w):
    """The menu of a card, one that is dropped where it was, and one that is made once, whatever happens halfway."""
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
    # Dropped where it was: nothing is sent, so no row is written.
    was = whole(ME)["cards"]
    _, x, y, *_ = w.find("button", "Paint the door")
    w.ui("ui_drag", x=int(x) + 40, y=int(y) + 20, to_x=int(x) + 60, to_y=int(y) + 24)
    time.sleep(1.2)
    assert whole(ME)["cards"] == was, "a card that stayed was written"
    # A column may be called anything. It is gone when the card is made: the card is there, but not in its place.
    board = whole(ME)["boards"][0]
    odd = [{**board["columns"][0], "name": "a|b", "done": False}] + board["columns"]
    def columns(now): ask("board.board_set", data={**board, "columns": now})
    columns(odd)
    w.ui("ui_key", keys=["cmd+r"])
    w.click("Add a card to a|b")
    w.write("What is it about?", "Only once")
    columns(board["columns"])
    w.click("Create")
    w.sees("has no column `a|b`")
    columns(odd)
    w.ui("ui_key", keys=["cmd+s", "cmd+s"])
    w.lacks("New card")
    once = [c for c in whole(ME)["cards"] if c["title"] == "Only once"]
    assert [(c["column"], c["code"]) for c in once] == [("a|b", "C2")], f"not one card in its column: {once}"
    # And pressed twice when nothing is wrong.
    w.click("Add a card to a|b")
    w.write("What is it about?", "Pressed twice")
    w.ui("ui_key", keys=["cmd+s", "cmd+s"])
    w.lacks("New card")
    time.sleep(1)
    more = [c for c in whole(ME)["cards"] if c["title"] == "Pressed twice"]
    assert len(more) == 1, f"two presses made {len(more)} cards"
    for c in once + more: ask("plan.item_remove", item={"kind": "card", "sid": c["sid"]})
    # Two moves in one column, the second before the answer to the first: the last goes to the top, then the first to the end.
    columns(odd)
    project = whole(ME)["project"]["sid"]
    for n, title in enumerate(("Move one", "Move two", "Move three"), 1):
        ask("board.card_set", data={"project_sid": project, "board_sid": board["sid"], "code": f"M{n}", "column": "a|b", "position": n, "title": title, "notes": "", "owner_sid": "", "checklist": [], "archived": False})
    w.ui("ui_key", keys=["cmd+r"])
    at = {t: [int(v) for v in w.find("button", f"Move {t}")[1:3]] for t in ("one", "three")}
    for t, y in (("three", at["one"][1] + 10), ("one", at["three"][1] + 150)):
        w.ui("ui_drag", x=at[t][0] + 40, y=at[t][1] + 20, to_x=at[t][0] + 44, to_y=y)
    def order(): return [(c["title"], c["position"]) for c in sorted(whole(ME)["cards"], key=lambda c: c["position"]) if c["column"] == "a|b"]
    truth(w, lambda: order() == [("Move three", 1), ("Move two", 2), ("Move one", 3)], "the second move was not worked out from the order that the first left")
    w.picture("two_moves")
    for c in whole(ME)["cards"]:
        if c["title"].startswith("Move "): ask("plan.item_remove", item={"kind": "card", "sid": c["sid"]})
    columns(board["columns"])


def from_template(w):
    """A project from a template keeps its purpose and its currency, unless another is given."""
    row = whole(f"{ME} template")["project"]
    ask("project.project_set", data={**row, "currency": "CHF", "purpose": {**row["purpose"], "statement": "Doors for all"}})
    for name, why, currency in ((f"{ME} plain", "", ""), (f"{ME} other", "Windows", "usd")):
        w.click("Projects")
        w.ui("ui_key", keys=["cmd+r"])
        w.click("New project")
        w.write("Name", name)
        if why: w.write("The purpose, in one sentence", why)
        if currency: w.write("EUR, or that of", currency)
        w.click("An empty project")
        w.click(f"{ME} template", "list item")
        w.click("Create")
        w.sees("Backlog")
        p = whole(name)["project"]
        assert (p["purpose"]["statement"], p["currency"], p["template"]) == (why or "Doors for all", currency.upper() or "CHF", False), p


def undo(w):
    """A card that is deleted comes back exactly as it was, with the money that was booked on it, also when another project is open."""
    p = whole(ME)
    card, project, who = p["cards"][0], p["project"]["sid"], p["members"]
    about = [{"kind": "card", "sid": card["sid"]}]
    booked = ask("resource.booking_set", data={"project_sid": project, "item_kind": "card", "item_sid": card["sid"], "target": "member", "target_sid": who[0]["sid"] if who else "", "amount": 2.5, "unit": "day", "note": ""})
    ask("money.entry_set", data={"project_sid": project, "title": "Two days", "note": "", "kind": "cost", "state": "done", "amount": 1234.56, "currency": "EUR", "center_sid": "", "resource_sid": "", "booking_sid": booked, "reference": "", "date": 1800000000})
    ask("code.code_link_set", data={"project_sid": project, "item_kind": "card", "item_sid": card["sid"], "repo": "test_no_such_repo", "path": "", "milestone": "", "issue": 0, "note": "test"})
    ask("plan.note_set", data={"project_sid": project, "item_kind": "card", "item_sid": card["sid"], "author_sid": "", "body": "red"})
    ask("project.decision_set", data={"project_sid": project, "date": 1800000000, "title": "First the door", "note": "", "kind": "other", "by": [], "about": about})
    row = whole(ME)["project"]
    ask("project.project_set", data={**row, "focus": {**row["focus"], "now": about}})
    def rows(): return {k: sorted(v, key=lambda r: r["sid"]) if isinstance(v, list) else v for k, v in whole(ME).items()}
    was = rows()
    w.click("Projects")
    w.click(ME)
    w.click("Board")
    w.click("Actions for Paint the door")
    w.click("Delete")
    w.sees("Delete “Paint the door”?")
    assert rows() == was, "the card went before it was asked"
    w.click("Delete", last=True)
    truth(w, lambda: [len(rows()[k]) for k in ("cards", "bookings", "code_links", "notes")] == [0, 0, 0, 0] and "Two days" not in str(rows()), "the card is not deleted")
    w.click(f"{ME} file")
    w.click("Undo")
    w.sees("It is back")
    now = rows()
    for k in was: assert now[k] == was[k], f"{k} came back different:\n{was[k]}\n{now[k]}"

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
    w.sees("Type Planner to go on", *(p["name"] for p in ask("project.project_list_full")))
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
            undo(w)
        except BaseException:
            w.picture("failed")
            raise
        finally:
            ui("ui_stop", window=NAME)
            clean()
    print("ok: what else the planner happ does")
