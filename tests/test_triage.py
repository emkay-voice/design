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
