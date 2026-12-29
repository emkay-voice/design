"""tools/family.py and its pytest plugin."""
import os
import sys

TOOLS = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "tools")
sys.path[:0] = [TOOLS, os.path.join(TOOLS, "family_names")]
import family  # noqa: E402
from family_names import clash  # noqa: E402


class Base:
    def _answer(self, msg_type, data): ...
    def _open(self, message=None): ...
    def stop(self): ...
    def ask(self, text, lang=None): ...


def why(name, own):
    return clash(name, own, vars(Base)[name])


def test_the_three_teachers_of_december_2026():
    assert why("_answer", lambda self, eid: 0)                                      # copyright: too few
    assert why("_answer", lambda self, lang, lines, conf, eid=None: 0)              # cooking: too many
    assert why("_answer", lambda self, lines, conf, eid=None, title="": 0)          # religion: fits, means another thing


def test_an_override_that_is_meant_passes():
    assert not why("_answer", lambda self, msg_type, data: 0)
    assert not why("_answer", lambda self, *args, **kwargs: 0)
    assert not why("_open", lambda self, _message=None: 0)
    assert not why("_open", lambda self: 0)
    assert not why("stop", lambda self: 0)
    assert not why("ask", lambda self, words: 0)            # a public name may call its arguments what it likes
    assert why("stop", lambda self, now: 0)


def test_the_test_step():
    wf = "jobs:\n  build:\n    steps:\n      - uses: a/b@v1\n      - run: |\n          pip install .\n          pytest -q\n"
    assert family.test_step(wf) == "pip install .\npytest -q\n"
    assert family.test_step("jobs:\n  b:\n    steps:\n      - run: make\n") is None
    assert family.test_step(None) is None


def test_shards_have_every_repo_once():
    names = [f"r{i}" for i in range(25)]
    out = family.shards(names, 4)
    assert len(out) == 4 and sorted(" ".join(out).split()) == sorted(names)
    assert family.shards(["a"], 4) == ["a"]


def test_the_report():
    good, bad = {"repo": "a", "ok": True, "tail": ""}, {"repo": "b", "ok": False, "tail": "boom", "names": ["B._x"]}
    assert family.report([good]).endswith("All pass.\n")
    text = family.report([good, bad])
    assert "1 of 2" in text and "`B._x`" in text and "boom" in text and "All pass." not in text
    assert "Not run" in family.report([good], ["a", "c"])
    assert "All pass." not in family.report([])
