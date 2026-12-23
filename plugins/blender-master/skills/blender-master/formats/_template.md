# Job module template

Every module in `formats/<id>/FORMAT.md` has these headings, in this order. Each one is also published as its own
specialist skill, `blender-<id>`, generated from this master by `scripts/sync.mjs` in the marketplace repo (see its
MAINTAINING.md): `name` and `description` become the specialist's frontmatter, `summary` its catalog and README line,
and the specialist ships this module with the master's whole SKILL.md, experts, references and scripts. A new module
needs a row in the master's table (row order is catalog order). Keep it short, and compose it from what the skill
already says: route to the files and calls, never copy them or add a number the skill does not hold.

```markdown
---
name: blender-<id>
description: Use when ... (triggers no other module and no other row of the table would claim)
summary: >-
  What the specialist does, one line, for the catalog and the README.
---

# <Job>

Status: full

## Fits when
The words that signal it, and "not when" pointing to the right module.

## Brief
What to settle for this kind, taken from the ask; at most one question to the user.

## Read
The expert and reference files, and the kit calls.

## Order of work
Numbered, on top of the master's steps.

## Check
What to measure and look at before handing over.

## Red flags
| Thought | Reality |
```
