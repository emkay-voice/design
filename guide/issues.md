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
| Emkay Home | The house, its images, the home with its brands, the people in it, and Home Assistant |
| Devices | emkay-bootable and the hardware: Brick, Capsule, the reference |
| Teachers | The teachers, their library and their data |
| Skills | All other skills |
| Plugins | Plugins and libraries that stand on their own |
| Out Loud | The skill that reads the paper, and what the paper is made with. The stories have their own board |
| Emkay Dev | Emkay Dev, Emkay Code, Emkay Blocks and Emkay Terminal |
| Klondike and Atlas | The maps of OpenVoiceOS and the books: Klondike, OVOS Atlas, the prospector, the routing judge, the guides |
| Tools and sites | The rest: the store, the manuals, emkay.ai, this repo … |

The tab *Areas* shows them one by one.

The first three are the **core**. When two things matter equally, the core comes first.

- **Change the Status in the project**, not the label: `tools/triage.py` runs
  every hour and gives the issue the label its Status says.
- **A new issue** comes into the project under New by itself. When it is
  created with one of the labels, it goes straight to the right place.
- `news` and `nugget` are left out: their issues are ideas for articles.

**Pull requests** are all in the tab *Pull requests*, also those without an issue.

- One from somebody else that no issue covers comes in under New, so nobody waits
  for an answer without us knowing. Write "Closes #12" in it, and the issue covers it.
- My own have no Status and stay off the board: the tab is enough.
- OVOS Localize's are [merged by themselves](languages.md#translations-from-ovos-localize).
  Those that can't be are listed in the issue "Translations to look at", which comes in under New.
