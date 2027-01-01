"""Carry a paper's board over to the paper's repo: "Emkay Out Loud" to emkay-voice/news, "OVOS Klondike Nugget" to emkay-voice/nugget.

    python3 tools/out_loud.py [news|nugget] [--dry]     news when no paper is named; --dry changes nothing and says what it would do

The board decides what goes in the paper and in which order, but the paper's own
workflows can't read a project. So the columns become milestones there:

- This issue and Next issue are the milestones "Issue 7" and "Issue 8". The order
  of the cards stands in the milestone's description: "Order: 12 7 15".
- An idea with a text (the label "drafted") goes from Ideas to Drafted.
- A new idea is added to the board, and one that is printed goes to Printed, where
  the card still shows which issue it was in.
- The issue "Proof: issue-7", where the paper is translated and printed, stands in
  Proof until it is closed. It is no story, so it gets no milestone.
- When an issue is printed its milestone is closed, and Next issue moves up.

Both papers work the same way. What differs is in PAPERS: which issues come on the board, what counts as a text,
whether a new issue is due two weeks after the one before, and which number the first issue has when there is no
milestone yet. The Nugget's signed pieces (the label "submission") get a card too; they are printed as they were sent,
so they still need "approved" as well.

Out Loud's runs every ten minutes (.github/workflows/out-loud-board.yml), the Nugget's from its own repo. It prints only numbers: the log is public.
"""
import collections
import re
import sys
from datetime import datetime, timedelta

ORG = "emkay-voice"
PAPERS = {
    "news": {"name": "Emkay Out Loud", "repo": "news", "project": 2, "cards": "idea,proof", "texts": ("drafted",), "days": 14, "first": 1},
    # no fixed day: the paper comes when there is enough to tell; issues 1 to 3 were printed before the board
    "nugget": {"name": "OVOS Klondike Nugget", "repo": "nugget", "project": 3, "cards": "idea,tip,submission,proof", "texts": ("drafted", "submission"), "days": 0, "first": 4},
}
PROOF, THIS, NEXT, DRAFTED, IDEAS, PRINTED = "Proof", "This issue", "Next issue", "Drafted", "Ideas", "Printed"
CONTENT = "id number state stateReason milestone{number title} labels(first:30){nodes{name}} repository{name}"


def number(title):
    m = re.fullmatch(r"Issue (\d+)", title or "")
    return int(m[1]) if m else 0


def column(card, now, moved_up=False):
    """Where a card belongs. card: {status, state, reason, milestone, drafted, proof}; now: the number of this issue. None: it leaves the board."""
    if card.get("proof"):
        return None if card["state"] == "CLOSED" else PROOF
    if card["state"] == "CLOSED":
        return None if card["reason"] == "NOT_PLANNED" else PRINTED
    if moved_up and card["status"] == NEXT:
        return THIS
    if card["status"] in (THIS, NEXT):
        return card["status"]
    if not card["status"] and number(card["milestone"]) in (now, now + 1):
        return THIS if number(card["milestone"]) == now else NEXT
    return DRAFTED if card["drafted"] else IDEAS


def sync(gh, gql, pages, dry=False, paper="news"):
    count, own = collections.Counter(), PAPERS[paper]
    REPO, PROJECT = own["repo"], own["project"]
    repo = f"repos/{ORG}/{REPO}"
    stones = {number(m["title"]): m for m in gh(f"{repo}/milestones?state=all&per_page=100") if number(m["title"])}
    now = min((n for n, m in stones.items() if m["state"] == "open"), default=max(stones, default=own["first"] - 1) + 1)
    # what was Next issue the last time is the first open one now: the one before it has been printed
    moved_up = (stones.get(now, {}).get("description") or "").startswith(NEXT)
    p = gql("""query($o:String!,$n:Int!){organization(login:$o){projectV2(number:$n){id
      field(name:"Status"){... on ProjectV2SingleSelectField{id options{id name}}}}}}""", o=ORG, n=PROJECT)["organization"]["projectV2"]
    items = [i for i in pages("""query($o:String!,$n:Int!,$after:String){organization(login:$o){projectV2(number:$n){
      items(first:100,after:$after,orderBy:{field:POSITION,direction:ASC}){pageInfo{hasNextPage endCursor} nodes{id isArchived
        fieldValueByName(name:"Status"){... on ProjectV2ItemFieldSingleSelectValue{name}} content{... on Issue{%s}}}}}}}""" % CONTENT,
                              ("organization", "projectV2", "items"), o=ORG, n=PROJECT) if (i["content"] or {}).get("id") and not i["isArchived"]]
    there = {i["content"]["id"] for i in items}
    for issue in pages("""query($q:String!,$after:String){search(query:$q,type:ISSUE,first:100,after:$after){
      pageInfo{hasNextPage endCursor} nodes{... on Issue{%s}}}}""" % CONTENT, ("search",), q=f"repo:{ORG}/{REPO} is:issue is:open label:{own['cards']}"):
        if issue.get("id") and issue["id"] not in there:
            item = "" if dry else gql("mutation($p:ID!,$c:ID!){addProjectV2ItemById(input:{projectId:$p,contentId:$c}){item{id}}}", p=p["id"], c=issue["id"])["addProjectV2ItemById"]["item"]["id"]
            items.append({"id": item, "fieldValueByName": None, "content": issue})
            count["new on the board"] += 1

    order = {THIS: [], NEXT: []}
    options = {o["name"]: o["id"] for o in p["field"]["options"]}
    for i in items:
        issue, was = i["content"], (i["fieldValueByName"] or {}).get("name")
        goes = column({"status": was, "state": issue["state"], "reason": issue["stateReason"], "milestone": (issue["milestone"] or {}).get("title"),
                       "drafted": bool(set(own["texts"]) & {l["name"] for l in issue["labels"]["nodes"]}),
                       "proof": "proof" in {l["name"] for l in issue["labels"]["nodes"]}}, now, moved_up)
        if goes == PROOF and PROOF not in options:
            continue
        if goes is None:
            count["taken off the board"] += 1
            if not dry:
                gql("mutation($p:ID!,$i:ID!){archiveProjectV2Item(input:{projectId:$p,itemId:$i}){clientMutationId}}", p=p["id"], i=i["id"])
            continue
        if goes != was:
            count["cards moved"] += 1
            if not dry:
                gql("""mutation($p:ID!,$i:ID!,$f:ID!,$o:String!){updateProjectV2ItemFieldValue(input:{projectId:$p,itemId:$i,fieldId:$f,
                  value:{singleSelectOptionId:$o}}){clientMutationId}}""", p=p["id"], i=i["id"], f=p["field"]["id"], o=options[goes])
        if goes in order:
            order[goes].append(issue)

    for name, n in ((THIS, now), (NEXT, now + 1)):
        says = f"{name}. Order: {' '.join(str(i['number']) for i in order[name]) or 'nothing chosen yet'}"
        if n not in stones:
            before = stones.get(n - 1, {}).get("due_on")
            due = {"due_on": (datetime.fromisoformat(before.replace("Z", "+00:00")) + timedelta(days=own["days"])).strftime("%Y-%m-%dT%H:%M:%SZ")} if before and own["days"] else {}
            count["milestones made"] += 1
            stones[n] = {"number": 0} if dry else gh(f"{repo}/milestones", "--input", "-", body={"title": f"Issue {n}", "description": says, **due})
        elif stones[n].get("description") != says:
            count["orders written"] += 1
            if not dry:
                gh("-X", "PATCH", f"{repo}/milestones/{stones[n]['number']}", "--input", "-", body={"description": says})
    for i in items:
        issue = i["content"]
        if issue["state"] == "CLOSED" or "proof" in {l["name"] for l in issue["labels"]["nodes"]}:
            continue
        want = next((n for name, n in ((THIS, now), (NEXT, now + 1)) if issue in order[name]), 0)
        if number((issue["milestone"] or {}).get("title")) != want or (issue["milestone"] and not want):
            count["milestones set"] += 1
            if not dry:
                gh("-X", "PATCH", f"{repo}/issues/{issue['number']}", "--input", "-", body={"milestone": stones[want]["number"] if want else None})
    print(f"{own['name']}: " + ("would do: " if dry else "") + (", ".join(f"{v} {k}" for k, v in count.items() if v) or "nothing to do"))


if __name__ == "__main__":
    import triage
    named = [a for a in sys.argv[1:] if not a.startswith("--")]
    sync(triage.gh, triage.gql, triage.pages, dry="--dry" in sys.argv, paper=named[0] if named else "news")
