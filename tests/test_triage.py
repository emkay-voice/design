import os, sys

import pytest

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
    assert area("ovos-network-log") == area("channel-watch") == "Plugins"
    assert area("ovos-skill-emkay-out-loud") == "Out Loud"
    assert area("ovos-people-plugin") == area("ovos-skill-home-panel") == area("ha-ovos-integration") == "Emkay Home"
    assert area("ovos-skill-home-example") == "Skills"
    assert area("code") == area("terminal") == "Emkay Dev"
    assert area("atlas") == area("ovos-routing-judge") == "Klondike and Atlas"
    assert area("store") == area("design") == "Tools and sites"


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


def issue(owner, repo="common-reading", labels=()):
    return {"id": f"{owner}/{repo}", "number": 61, "state": "OPEN",
            "repository": {"name": repo, "isArchived": False, "owner": {"login": owner}},
            "labels": {"nodes": [{"name": l} for l in labels]}}


def test_issues_outside_emkay_voice_are_left_alone(monkeypatch, capsys):
    import triage
    p = {"id": "P", "field": {"id": "F", "options": []}, "area": {"id": "A", "options": []}}
    items = [{"id": "1", "fieldValueByName": None, "area": None, "content": issue("andlo", labels=["next"])},
             {"id": "2", "fieldValueByName": {"name": "Now"}, "area": None, "content": issue("emkay-voice", "emkay")}]
    monkeypatch.setattr(triage, "project", lambda: (p, items))
    monkeypatch.setattr(triage, "open_issues", lambda: [])
    monkeypatch.setattr(triage, "gql", lambda *a, **k: pytest.fail("no writes in a dry run"))
    monkeypatch.setattr(sys, "argv", ["triage.py", "--dry-run"])
    assert triage.ours(issue("emkay-voice")) and triage.ours(issue("Emkay-Voice"))
    assert not triage.ours(issue("andlo"))
    triage.main()
    out = capsys.readouterr().out
    assert "back to New" not in out              # only andlo's issue had no Status
    assert "1 given an area" in out              # emkay-voice's did; andlo's didn't
    assert "1 open issues" in out and "1 from outside emkay-voice left alone" in out
