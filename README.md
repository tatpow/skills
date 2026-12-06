# skills

[English](#english) · [Русский](#русский)

---

## English

Personal collection of modular AI agent skills following the open [Agent Skills](https://agentskills.io) (`SKILL.md`) format. Compatible with `npx skills` (Antigravity, Claude Code, Cursor, Codex, GitHub Copilot, Gemini CLI, etc.) and Claude Code plugin marketplaces.

### Installation

#### Using the Skills CLI (recommended)

List all available skills without installing:

```bash
npx skills add tatpow/skills --list
```

Install all skills or pick specific ones interactively:

```bash
npx skills add tatpow/skills
```

Install a single skill directly:

```bash
npx skills add tatpow/skills --skill <skill-name>
```

#### Using Claude Code Plugin Marketplace

Register this repository as a marketplace and install the curated bundle:

```bash
/plugin marketplace add tatpow/skills
/plugin install tatpow-skills@tatpow-skills
```

#### Manual installation

Copy any skill directory (`skills/<category>/<skill-name>/`) into your agent's skills directory (for example, `~/.agents/skills/` or `.claude/skills/`).

### Repository Structure

```text
skills/
├── .claude-plugin/
│   └── marketplace.json      # Claude Code marketplace manifest (promoted skills)
├── docs/
│   └── SKILL_TEMPLATE.md     # Starter template and authoring checklist
├── skills/
│   ├── engineering/          # Code, architecture, testing, developer workflows (promoted)
│   ├── productivity/         # Planning, research, everyday workflows (promoted)
│   ├── content/              # Presentations, writing, media workflows (promoted)
│   ├── misc/                 # Niche or occasional utilities (not in default bundle)
│   └── in-progress/          # Drafts and experimental skills (not in default bundle)
├── LICENSE
└── README.md
```

Skills in `engineering/`, `productivity/`, and `content/` are included in the `.claude-plugin/marketplace.json` plugin bundle. Skills in `misc/` and `in-progress/` remain installable individually via `npx skills add` or manually, without cluttering the default plugin install.

### Available Skills

| Skill | Category | Description | Install |
| :--- | :--- | :--- | :--- |
| [`present-simple`](./skills/content/present-simple) | `content` | Create a reference-faithful PowerPoint deck (Simplified Native or Studio Web-First Layered PPTX) and a companion read-aloud PDF with upfront approval of mode, sources, and visuals. | `npx skills add tatpow/skills --skill present-simple` |

### Adding a New Skill

See [`docs/SKILL_TEMPLATE.md`](./docs/SKILL_TEMPLATE.md) for the `SKILL.md` template and checklist.

### License

Licensed under the [GNU Affero General Public License v3.0](./LICENSE).

---

## Русский

Личная коллекция модульных скиллов для ИИ-агентов в открытом формате [Agent Skills](https://agentskills.io) (`SKILL.md`). Репозиторий совместим с `npx skills` (Antigravity, Claude Code, Cursor, Codex, GitHub Copilot, Gemini CLI и др.) и с маркетплейсом плагинов Claude Code.

### Установка

#### Через Skills CLI (рекомендуется)

Посмотреть список всех доступных скиллов без установки:

```bash
npx skills add tatpow/skills --list
```

Установить все скиллы или выбрать нужные в интерактивном режиме:

```bash
npx skills add tatpow/skills
```

Установить конкретный скилл:

```bash
npx skills add tatpow/skills --skill <skill-name>
```

#### Через маркетплейс плагинов Claude Code

Подключить репозиторий как маркетплейс и установить основной набор скиллов:

```bash
/plugin marketplace add tatpow/skills
/plugin install tatpow-skills@tatpow-skills
```

#### Вручную

Скопируйте папку нужного скилла (`skills/<category>/<skill-name>/`) в каталог скиллов вашего агента (например, `~/.agents/skills/` или `.claude/skills/`).

### Структура репозитория

```text
skills/
├── .claude-plugin/
│   └── marketplace.json      # Манифест маркетплейса Claude Code (основные скиллы)
├── docs/
│   └── SKILL_TEMPLATE.md     # Шаблон нового скилла и чек-лист
├── skills/
│   ├── engineering/          # Разработка, архитектура, тесты, инженерные задачи (в бандле)
│   ├── productivity/         # Планирование, ресёрч и рабочие процессы (в бандле)
│   ├── content/              # Презентации, тексты и медиа (в бандле)
│   ├── misc/                 # Узкоспециализированные и редкие скиллы (вне бандла)
│   └── in-progress/          # Черновики и эксперименты (вне бандла)
├── LICENSE
└── README.md
```

Скиллы из категорий `engineering/`, `productivity/` и `content/` попадают в основной бандл `.claude-plugin/marketplace.json`. Скиллы из `misc/` и `in-progress/` не включаются в бандл по умолчанию, но их можно установить отдельно через `npx skills add` или вручную.

### Доступные скиллы

| Скилл | Категория | Описание | Установка |
| :--- | :--- | :--- | :--- |
| [`present-simple`](./skills/content/present-simple) | `content` | Создание презентации PowerPoint по визуальному референсу (Simplified Native или Studio Web-First Layered PPTX) и сопутствующего PDF-текста для выступления с предварительным согласованием режима, источников и визуала. | `npx skills add tatpow/skills --skill present-simple` |

### Как добавить новый скилл

Шаблон `SKILL.md` и чек-лист добавления находятся в [`docs/SKILL_TEMPLATE.md`](./docs/SKILL_TEMPLATE.md).

### Лицензия

Распространяется по лицензии [GNU Affero General Public License v3.0](./LICENSE).
