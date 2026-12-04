# Skill Template / Шаблон скилла

Use this template when adding a new skill under `skills/<category>/<skill-name>/SKILL.md`.

Each skill lives in its own folder:

```text
skills/<category>/<skill-name>/
├── SKILL.md          # Required: metadata frontmatter + instructions
├── references/       # Optional: detailed docs loaded on demand
├── scripts/          # Optional: helper scripts the agent can run
└── assets/           # Optional: templates, schemas, static resources
```

> Keep this file in `docs/` rather than naming it `SKILL.md`, so skill discovery tools (`npx skills add`) do not list the template as an installable skill.

## `SKILL.md` Starter

```markdown
---
name: my-skill-name
description: Short summary of what this skill does and when the agent should use it.
---

# My Skill Name

## Goal

Explain the outcome this skill produces.

## When to Use

- Trigger condition 1
- Trigger condition 2

## Workflow

1. Step one.
2. Step two.
3. Verify the result before finishing.

## Constraints

- Explicit rules, limits, or pitfalls to avoid.
```

## Checklist for Adding a Skill

1. Pick a category: `engineering`, `productivity`, `content`, `misc`, or `in-progress`.
2. Make sure `name` in YAML frontmatter is lowercase kebab-case and matches the folder name.
3. If the skill is promoted (`engineering`, `productivity`, or `content`), add `"./skills/<category>/<skill-name>"` to `.claude-plugin/marketplace.json`.
4. Add the skill to the catalog tables in `README.md` (EN and RU).
