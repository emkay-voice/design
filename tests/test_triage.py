import os, sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "tools"))
from triage import area, first_status, label_changes  # noqa: E402


def test_a_new_issue_goes_under_new():
    assert first_status(set()) == "New"
    assert first_status({"bug"}) == "New"


def test_an_issue_with_a_label_goes_where_it_says():
    assert first_status({"bug", "next"}) == "Next"
    assert first_status({"later", "waiting"}) == "Later"
    assert first_status({"next", "waiting"}) == "Waiting"


def test_the_status_becomes_the_label():
    assert label_changes("Next", {"later", "bug"}) == ({"next"}, {"later"})
    assert label_changes("Now", {"next", "waiting"}) == ({"now"}, {"next", "waiting"})
    assert label_changes("Waiting", {"now"}) == ({"waiting"}, {"now"})


def test_nothing_changes_when_they_agree():
    assert label_changes("Later", {"later", "waiting"}) == (set(), set())
    assert label_changes("Waiting", {"next", "waiting"}) == (set(), set())
    assert label_changes("New", {"bug"}) == (set(), set())


def test_the_area_comes_from_the_repo():
    assert area("emkay") == area("ovos-gui-web") == "Emkay"
    assert area("emkay-home-bootable") == area("ovos-home-plugin-homey") == "Emkay Home"
    assert area("emkay-bootable") == "Devices"
    assert area("ovos-skill-math-teacher") == area("ovos-teacher-core") == "Teachers"
    assert area("ovos-skill-calendar") == "Skills"
    assert area("ovos-PHAL-plugin-netpolicy") == "Plugins"
    assert area("store") == area("atlas") == area("ovos-routing-judge") == "Tools and sites"


def test_where_a_story_belongs_on_the_papers_board():
    from out_loud import column
    card = {"status": "Ideas", "state": "OPEN", "reason": None, "milestone": None, "drafted": False}
    assert column(card, 3) == "Ideas"
    assert column({**card, "drafted": True}, 3) == "Drafted"
    assert column({**card, "status": "Next issue", "drafted": True}, 3) == "Next issue"
    assert column({**card, "status": "Next issue"}, 3, moved_up=True) == "This issue"
    assert column({**card, "status": None, "milestone": "Issue 3"}, 3) == "This issue"      # the writer's own
    assert column({**card, "status": "This issue", "state": "CLOSED", "reason": "COMPLETED"}, 3) == "Printed"
    assert column({**card, "state": "CLOSED", "reason": "NOT_PLANNED"}, 3) is None
    assert column({**card, "status": None, "proof": True}, 3) == "Proof"
    assert column({**card, "status": "This issue", "proof": True}, 3) == "Proof"        # it is no story
    assert column({**card, "status": "Proof", "proof": True, "state": "CLOSED", "reason": "COMPLETED"}, 3) is None
