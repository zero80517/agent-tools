# A missing required tool blocks only that skill's installation

Status: accepted

The `docx` skill needs `pandoc` to read `.docx` files, and this collection has
its first case of a skill that depends on an external binary. There is no
installer to enforce this: installation is the documented copy loops in
`INSTALL.md`, text a human (or agent) runs. The decision has three parts, and
all of them are deliberate.

**Declaration.** A skill's required tools are declared as an optional
`requires` field on its `sources.json` entry (`docx`: `["pandoc"]`). It lives
there, not inside the skill folder, because `scripts/fetch.py --apply` replaces
a stored skill byte-for-byte and deletes any local file upstream doesn't have.
The field is declaration-only: `fetch.py` preserves it through its JSON
round-trip but never reads it, and the `INSTALL.md` text is the sole
enforcement — the two are coupled by human discipline, not by code. If the
collection ever grows a real installer or CI check, it should read `requires`
rather than invent a second list.

**Blocking.** A missing required tool blocks **only that skill**: both copy
loops in `INSTALL.md` skip the skill with a message and continue with the rest.
Blocking the whole installation was rejected because pandoc serves only one
skill's read path — users who never touch Word files still get the other seven
skills.

**Scope.** `requires` is an intentionally non-exhaustive subset of a skill's
real dependencies. The upstream `docx` SKILL.md also names LibreOffice
(`soffice`), `pdftoppm` (Poppler) and the npm `docx` package; none is enforced
yet. Do not read a short `requires` list as "this skill needs nothing else" —
read it as "these are the tools the collection refuses to install without."

## Considered Options

- **Block the entire installation on a missing tool.** Rejected: punishes
  users who don't use the affected skill.
- **A requirements file inside the skill folder.** Rejected: the next
  `fetch.py --apply` wipes any local file upstream doesn't carry.
- **An installer script that checks requirements.** Rejected: this collection
  installs by documented text on purpose; adding an executable installer is a
  bigger commitment than the problem.
- **Enforce all of docx's declared dependencies.** Rejected for now: pandoc
  alone unblocks the skill's core read path; the others can follow into
  `requires` when there is a reason to block on them.
