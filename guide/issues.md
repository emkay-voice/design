# Issues

Every open issue says what it is and how much it matters, with the same labels
in every repo. All of them are in one project, *Emkay overview*.

**What it is** – one of `bug`, `enhancement`, `idea` (not decided yet),
`review` (somebody needs to read, listen or try it), `documentation`.

**How much it matters** – the project's Status, and a label that follows it:

| Status | Label | |
|---|---|---|
| New | | Just come in, nobody has looked at it yet |
| Now | `now` | Being worked on, or first in line – at most 10 |
| Next | `next` | Important, after Now |
| Waiting | `waiting` | Waiting for an answer, a person or hardware |
| Later | `later` | Good, but no hurry |

- **Change the Status in the project**, not the label: `tools/triage.py` runs
  every hour and gives the issue the label its Status says.
- **A new issue** comes into the project under New by itself. When it is
  created with one of the labels, it goes straight to the right place.
- `news` and `nugget` are left out: their issues are ideas for articles.
