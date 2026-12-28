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

**Which part it is** – the project's Area, given from the repo's name (`AREAS` in
`tools/triage.py`) and free to change by hand:

| Area | |
|---|---|
| Emkay | Emkay itself, its screen, My Emkay, and the plugins it is built on |
| Emkay Home | The house, its images, and the home with its brands |
| Devices | emkay-bootable and the hardware: Brick, Capsule, the reference |
| Teachers | The teachers, their library and their data |
| Skills | All other skills |
| Plugins | Plugins and integrations that stand on their own |
| Tools and sites | Emkay Dev, Emkay Code, the store, Klondike, OVOS Atlas, this repo … |

The first three are the **core**. When two things matter equally, the core comes first.

- **Change the Status in the project**, not the label: `tools/triage.py` runs
  every hour and gives the issue the label its Status says.
- **A new issue** comes into the project under New by itself. When it is
  created with one of the labels, it goes straight to the right place.
- `news` and `nugget` are left out: their issues are ideas for articles.
