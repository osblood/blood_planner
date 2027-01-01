#!/usr/bin/env python3
"""The main work in the planner happ, on the real planner of this Hero, in a window that is not on the screen.

    window_test.py [HNAV] [FOLDER]     FOLDER: where pictures go

It opens the happ in this repo, not the one in the running program. It makes a project and a to-do whose names start with test_, and takes them away again.
"""
import os, re, sys, time

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
LIB = os.environ.get("BLOOD_LIB") or os.path.expanduser("~/hero/code/blood_lib")
sys.path.insert(0, f"{LIB}/testing")
from blood_ui import Ui

WINDOW, PROJECT, TODO = "test_planner_happ", f"test_window_{os.getpid()}", f"test_todo_{os.getpid()}"


def happ(hnav, window, page="main?page=today"):
    """The command that opens it. It starts dark and at a place of its own, whatever this machine likes and was last at."""
    return [os.path.abspath(hnav), "--dark", "--app", f"{ROOT}/services/hero_planner/happs2/planner", "--page", page, "--debug", window]


class Window:
    """The happ asks the service beside the window, so what is looked for may take a moment."""

    def __init__(self, ui, pictures): self.ui, self.pictures, self.n = ui, pictures, 0

    def all(self): return self.ui("ui_elements")

    def wait(self, what, seconds=6):
        end = time.time() + seconds
        while True:
            try: return what()
            except (AssertionError, IndexError, StopIteration):
                if time.time() > end: raise
                time.sleep(0.05)

    def find(self, role, label, last=False):
        """The id and the place of an element whose label starts like this."""
        def look():
            hits = re.findall(rf'^(\w+)\s+{role} "(?:" = ")?{re.escape(label)}.*?  at (-?\d+),(-?\d+) size (\d+)x(\d+)', self.all(), re.M)
            assert hits, f"no {role} {label!r} in\n{self.all()}"
            return hits[-1 if last else 0]
        return self.wait(look)

    def click(self, label, role="button", last=False): self.ui("ui_click", on=self.find(role, label, last)[0])

    def tick(self, label):
        """The tick before a line: a switch without a name, at the same height."""
        _, _, y, _, high = self.find("button", label)
        hits = [i for i, at, h in re.findall(r'^(\w+)\s+switch .*?  at -?\d+,(-?\d+) size \d+x(\d+)', self.all(), re.M) if int(y) <= int(at) + int(h) // 2 <= int(y) + int(high)]
        self.ui("ui_click", on=hits[0])

    def write(self, label, text):
        # A field that moves while it is pressed is missed: press again until it has the focus.
        def there():
            i = self.find("text field", label)[0]
            self.ui("ui_click", on=i)
            assert re.search(rf'^{i}\s.*\[[^\]]*focused', self.all(), re.M), f"{label} does not get the focus"
        self.wait(there)
        self.ui("ui_type", text=text)

    def drag(self, label, to):
        """A card to the column with this name. The service is asked where it goes, and it lies there when the answer is in."""
        _, x, y, *_ = self.find("button", label)
        _, at, *_ = self.find("text", to)
        self.ui("ui_drag", x=int(x) + 40, y=int(y) + 30, to_x=int(at) + 60, to_y=int(y) + 30)
        def there(): assert abs(int(self.find("button", label)[1]) - int(at)) < 60, f"{label} is not in {to}"
        self.wait(there)

    def sees(self, *texts):
        def look():
            for t in texts: assert t in self.all(), f"{t!r} is not in\n{self.all()}"
        self.wait(look)

    def lacks(self, text):
        def look(): assert text not in self.all(), f"{text!r} is still there"
        self.wait(look)

    def picture(self, name):
        self.n += 1
        if self.pictures: open(f"{self.pictures}/{self.n:02}_{name}.png", "wb").write(self.ui.picture("ui_screenshot"))


def use(w):
    w.sees("New project")
    w.picture("start")
    # A project: a name is enough, and it has a board.
    w.click("New project")
    w.click("Create")
    w.sees("Give it a name first.")
    w.write("Name", PROJECT)
    w.picture("new_project")
    w.click("Create")
    w.sees("Backlog", "This week", "Doing", "Review", "Done")
    # Two cards, one with a step.
    for title in ("First card", "Second card"):
        w.click("Card")
        w.write("What is it about?", title)
        if title == "First card":
            w.write("Add a step", "Call them")
            w.ui("ui_key", keys=["Enter"])
            w.sees("Remove Call them")
        w.picture("card")
        w.click("Create")
        w.sees(title)
    # Dragged to another column, and there it stays.
    w.drag("First card", "Doing")
    w.picture("board")
    # Changed.
    w.click("First card")
    w.sees("Edit card", "Call them")
    w.write("What is it about?", " changed")
    w.ui("ui_key", keys=["ctrl+s"])
    w.lacks("Edit card")
    w.sees("First card changed")
    # Too many cards in Doing is a signal about the board. Pressing it opens nothing that can delete the board.
    for title in ("Third card", "Fourth card", "Fifth card"):
        w.click("Add a card to Doing")
        w.write("What is it about?", title)
        w.click("Create")
        w.sees(title)
    w.click("Overview")
    w.sees("4 cards in Doing, limit is 3")
    w.click("Doing  Board")
    w.lacks("Edit board")
    assert not re.search(r'button "Delete', w.all()), "a press on the signal offers to delete the board"
    w.picture("signal")
    w.click("Board")
    w.sees("First card changed", "Fifth card")
    # The plan: a milestone, and what it needs.
    w.click("Plan", last=True)
    w.click("First milestone")
    w.write("What is it about?", "Open the doors")
    w.click("Create")
    w.sees("Open the doors")
    w.click("Requirement")
    w.write("What is it about?", "There is a key")
    w.click("Create")
    w.sees("There is a key")
    w.lacks("Not in a milestone")
    w.picture("plan")
    # A threat, with a deliverable that answers it, there and back.
    w.click("SWOT")
    w.click("Add to threats")
    w.write("What is it about?", "The street is closed")
    w.click("Create")
    w.sees("The street is closed", "Nothing answers it yet", "1 risk has no answer yet")
    w.click("Attach")
    w.click("New deliverable for this", "list item")
    w.sees("Linked with", "T1  The street is closed")
    w.write("What is it about?", "A way around")
    w.click("Create")
    w.lacks("Nothing answers it yet")
    w.picture("swot")
    w.click("D1")
    w.sees("Edit deliverable", "T1  The street is closed")
    w.click("Cancel")
    w.sees("Not in a milestone", "A way around")
    # What is there is found by a few letters: in the list, and in an editor.
    w.click("SWOT")
    w.click("Add to strengths")
    w.write("What is it about?", "A good street")
    w.click("Create")
    w.click("Attach to A good street")
    w.ui("ui_type", text="way ar")
    w.ui("ui_key", keys=["Enter"])
    w.sees("Attached")
    w.click("S1")
    w.sees("Answered by", "D1  A way around")
    w.write("Find a deliverable", "key")
    w.click("R1")
    w.picture("links")
    w.click("Save")
    w.sees("R1  There is a key")
    # A person, a budget and what was spent.
    w.click("People")
    w.click("Person")
    w.write("Name", "Test Person")
    w.click("Create")
    w.sees("Test Person")
    w.click("Money")
    w.click("Budget")
    w.write("Name", "Test budget")
    w.write("0", "1000")
    w.click("Create")
    w.sees("Test budget", "1,000")
    w.click("Entry", last=True)
    w.write("What is it about?", "Paint")
    w.write("0", "250")
    w.picture("entry")
    w.click("Create")
    w.sees("Paint", "250")
    w.picture("money")
    # A to-do: added, done, deleted, back, deleted.
    w.click("To-dos")
    w.write("What has to be done?", TODO)
    w.ui("ui_key", keys=["Enter"])
    w.sees(TODO)
    w.picture("todos")
    # Done, and open again.
    w.tick(TODO)
    w.lacks(TODO)
    w.click("Show ")
    w.sees("Hide done", TODO)
    w.tick(TODO)
    if "Hide done" in w.all(): w.click("Hide done")
    w.sees(TODO)
    for _ in range(2):
        w.click(f"Edit {TODO}") if f'button "Edit {TODO}' in w.all() else w.click(TODO)
        w.click("Delete")
        w.click("Delete", last=True)
        w.sees("is deleted")
        if _ == 0:
            w.click("Undo")
            w.lacks("is deleted")
            w.sees(TODO)
    # The look, and the project goes.
    w.click("Light" if re.search(r'button "Light', w.all()) else "Dark")
    w.click("Today")
    w.picture("light")
    w.click(PROJECT)
    w.click("Edit project")
    w.click("Delete")
    w.picture("sure")
    w.click("Delete", last=True)
    w.lacks(PROJECT)
    faults = w.ui("ui_check")
    print(faults)


def clean(w):
    """Takes away what a test that failed left."""
    w.sees("New project")
    if PROJECT in w.all():
        w.click(PROJECT)
        w.click("Edit project")
        w.click("Delete")
        w.click("Delete", last=True)
    w.click("To-dos")
    if TODO in w.all():
        w.click(TODO)
        w.click("Delete")
        w.click("Delete", last=True)


if __name__ == "__main__":
    hnav = sys.argv[1] if len(sys.argv) > 1 else os.path.expanduser("~/hero/bin/hnav")
    with Ui() as ui:
        ui("ui_start", window=WINDOW, command=happ(hnav, WINDOW))
        w = Window(ui, sys.argv[2] if len(sys.argv) > 2 else "")
        try: use(w)
        except BaseException:
            w.picture("failed")
            ui("ui_stop", window=WINDOW)
            ui("ui_start", window=WINDOW, command=happ(hnav, WINDOW))
            clean(w)
            raise
        finally: ui("ui_stop", window=WINDOW)
    print("ok: the main work in the planner happ")
