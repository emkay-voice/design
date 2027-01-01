import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools"))
import out_loud  # noqa: E402

OPTIONS = [{"id": f"o-{n}", "name": n} for n in ("Proof", "This issue", "Next issue", "Drafted", "Ideas", "Printed")]


def issue(n, *labels, milestone=None):
    return {"id": f"I{n}", "number": n, "state": "OPEN", "stateReason": None, "milestone": milestone and {"number": 1, "title": milestone},
            "labels": {"nodes": [{"name": x} for x in labels]}, "repository": {"name": "x"}}


def github(stones, cards, found):
    """GitHub, played by lists: the milestones, the cards on the board, and what a search finds. Every change is written down."""
    done = []

    def gh(*args, body=None):
        done.append((args, body))
        return stones if args[0].endswith("milestones?state=all&per_page=100") else {"number": 9}

    def gql(query, **v):
        if query.lstrip().startswith("mutation"):
            done.append((query.split("(")[1].split("{")[1].split("(")[0].strip(), v))
            return {"addProjectV2ItemById": {"item": {"id": "new"}}}
        done.append(("read", v))
        return {"organization": {"projectV2": {"id": "P", "field": {"id": "F", "options": OPTIONS}}}}

    def pages(query, path, **v):
        done.append(("pages", v))
        return iter(cards if path[0] == "organization" else found)
    return gh, gql, pages, done


def card(i, status=None):
    return {"id": f"item-{i['number']}", "isArchived": False, "fieldValueByName": status and {"name": status}, "content": i}


def test_out_loud_is_as_before(capsys):
    stones = [{"number": 1, "title": "Issue 7", "state": "open", "description": "This issue. Order: 12", "due_on": "2027-01-22T00:00:00Z"}]
    gh, gql, pages, done = github(stones, [card(issue(12, "idea", "drafted"), "This issue")], [issue(15, "idea", "drafted")])
    out_loud.sync(gh, gql, pages)
    assert ("pages", {"q": "repo:emkay-voice/news is:issue is:open label:idea,proof"}) in done
    assert ("read", {"o": "emkay-voice", "n": 2}) in done
    made = [b for a, b in done if a[:1] == ("repos/emkay-voice/news/milestones",)]
    assert made == [{"title": "Issue 8", "description": "Next issue. Order: nothing chosen yet", "due_on": "2027-02-05T00:00:00Z"}]
    assert capsys.readouterr().out.startswith("Emkay Out Loud: 1 new on the board, 1 cards moved, 1 milestones made")


def test_the_nugget_has_its_own_board_and_no_fixed_day(capsys):
    gh, gql, pages, done = github([], [card(issue(3, "tip", "drafted"), "This issue")], [issue(20, "submission"), issue(21, "tip")])
    out_loud.sync(gh, gql, pages, paper="nugget")
    assert ("pages", {"q": "repo:emkay-voice/nugget is:issue is:open label:idea,tip,submission,proof"}) in done and ("read", {"o": "emkay-voice", "n": 3}) in done
    made = [b for a, b in done if a[:1] == ("repos/emkay-voice/nugget/milestones",)]
    assert made == [{"title": "Issue 4", "description": "This issue. Order: 3"}, {"title": "Issue 5", "description": "Next issue. Order: nothing chosen yet"}]
    moved = [v["o"] for a, v in done if a == "updateProjectV2ItemFieldValue"]
    assert moved == ["o-Drafted", "o-Ideas"]        # a signed piece is a text; a new tip is an idea
    assert capsys.readouterr().out.startswith("OVOS Klondike Nugget: 2 new on the board")


def test_dry_changes_nothing(capsys):
    gh, gql, pages, done = github([], [card(issue(3, "tip"), None)], [issue(21, "tip")])
    out_loud.sync(gh, gql, pages, dry=True, paper="nugget")
    assert not [a for a, _ in done if isinstance(a, str) and a not in ("read", "pages")] and not [a for a, _ in done if isinstance(a, tuple) and a[0] in ("-X",) or a[:1] == ("repos/emkay-voice/nugget/milestones",)]
    assert capsys.readouterr().out.startswith("OVOS Klondike Nugget: would do:")
