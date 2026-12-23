"""What tools/localize.py merges by itself, and what it leaves."""
import os, sys

import pytest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "tools"))
import localize as L


def pr(**over):
    repo = {"full_name": "emkay-voice/ovos-skill-when"}
    return {"user": {"login": L.BOT[0], "id": L.BOT[1]}, "draft": False,
            "head": {"repo": repo}, "base": {"repo": repo, "ref": "main"}, **over}


def test_only_the_app_itself():
    L.check_origin(pr())
    for bad in (pr(user={"login": L.BOT[0], "id": 1}), pr(user={"login": "someone", "id": L.BOT[1]}),
                pr(head={"repo": {"full_name": "someone/ovos-skill-when"}}), pr(head={"repo": None}),
                pr(draft=True), pr(base={"repo": {"full_name": "emkay-voice/ovos-skill-when"}, "ref": "dev"})):
        with pytest.raises(L.Left):
            L.check_origin(bad)


@pytest.mark.parametrize("name", ["locale/kab/plan.intent", "ovos_teacher_core/locale/kab/dont_know.voc",
                                  "locale/sv-FI/dialog/hello.dialog"])
def test_new_texts(name):
    assert L.check_files([{"filename": name, "status": "added"}])[0][0] == name


@pytest.mark.parametrize("name,status", [
    ("locale/da-DK/plan.intent", "modified"), ("locale/kab/plan.intent", "removed"),
    ("locale/kab/skill.json", "added"), ("locale/kab/x.py", "added"), ("__init__.py", "added"),
    (".github/workflows/x.dialog", "added"), ("locale/../x/kab/a.voc", "added")])
def test_anything_else_is_left(name, status):
    ok = {"filename": "locale/kab/plan.intent", "status": "added"}
    with pytest.raises(L.Left):
        L.check_files([ok, {"filename": name, "status": status}])


def test_the_same_fields():
    L.check_text("a", "{command} ɣef {time}\n", "at {time} {command}\n{command}\n")
    for text in ("{command}", "{command} {time} {x}", "{command} {tme}", "", "a\x00{command}{time}"):
        with pytest.raises(L.Left):
            L.check_text("a", text, "{command} at {time}")


def test_english_in_either_spelling():
    assert L.english(["locale/en-us/a.voc"], "locale", "a.voc") == "locale/en-us/a.voc"
    assert L.english(["locale/en-US/a.voc"], "locale", "a.voc") == "locale/en-US/a.voc"
    assert L.english(["x/locale/en-US/a.voc"], "locale", "a.voc") is None


def test_the_build():
    run = lambda c, s="completed": {"status": s, "conclusion": c}
    assert L.build([run("success"), run("skipped")]) == "green"
    assert L.build([run("success"), run("failure")]) == "red"
    assert L.build([run("success"), run(None, "in_progress")]) == "running"
    assert L.build([run("skipped")]) == L.build([]) == "none"
