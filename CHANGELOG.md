# Changelog

All notable changes to this repository are documented here. The format follows
[Keep a Changelog](https://keepachangelog.com/en/1.1.0/), versions follow
`MAJOR.MINOR.PATCH`, and [`VERSION`](VERSION) is the single source of truth.
Releases are tagged `v<VERSION>` on `main`.

## [Unreleased]

### Added

- `## Capability tiers` section in every skill (Core, Enhanced, Fallback) and in the skill template, so agents know what runs on the Python standard library alone, what needs host tools or an API, and how to degrade honestly.
- `lineeks-gpt-image-2` reference on prompt craft: six-block prompt structure, category patterns, text-in-image rules, preservation constraints, lighting phrases, and the realism polish template.
- `## References` index tables linking every file under `references/`, with a required section whenever the directory exists.
- `tools/check.py` checks for capability tiers, reference index integrity, the 200-line SKILL.md budget, and catalog/docs sync with `skills/` (README, README-EN, `agent-install.md`, `docs/skills/<name>.md`, dead links).
- `lineeks-gpt-image-2`: `--image` (repeatable) switches to the `images/edits` endpoint with multipart upload of one `image` or repeated `image[]` reference images, plus optional `--mask` for inpainting; add tests and document edit prompts.
- `lineeks-culture-wall`: plan campus culture walls, exhibition walls, bulletin boards, and wayfinding from brief to buildable specification, with references for wall formats and themes, materials and processes, visual prompts, and audit/quotation rules.

### Changed

- Refreshed `README.md` and `README-EN.md` with three bilingual SVG diagrams (skill map, request flow, skill anatomy) under `docs/assets/`, plus a short "how it works" section.
- Simplified README.md and README-EN.md: short per-skill summaries, internal anchors, and minimal copyable install prompts.
- Moved the agent install index to root `agent-install.md` and reduced it to a skill-name/directory index.
- Condensed each Skill detail page to a short summary plus one install prompt.

### Removed

- Removed `tools/install.ps1` and `tools/install.sh`; installation is now performed by the user's agent through directory copy.
- Removed installer smoke tests from CI and all installer commands from user-facing docs.

## [0.8.0] - 2026-12-11

### Added

- `lineeks-pptx`: create, inspect, and validate PowerPoint decks using a stdlib-only JSON-to-PPTX workflow with theme-aware layouts, speaker notes, and QA checks.
- `lineeks-frontend-design`: guide distinctive UI and web visual design with subject-grounded art direction, typography, layout, copy, and anti-template review.
- `lineeks-theme-factory`: bundle ten themes with validation, HTML preview, and CSS/JSON design-token export.
- `lineeks-pdf`: inspect and validate PDF structure, create simple vector PDFs, and document workflows and QA for merge, OCR, forms, and proofs.
- `lineeks-canvas-design`: generate deterministic SVG posters and covers from a written visual philosophy, with optional PNG/PDF conversion.
- Per-skill Chinese detail pages and tests for the new script-based skills.

### Changed

- README, README-EN, the agent install index, and plugin description now cover the expanded skill catalog.

## [0.7.0] - 2026-12-08

### Changed

- Flattened the repository to the Agent Skills standard: skills live directly in
  `skills/<name>/`; removed `skills/common/`, platform scopes, platform
  appendices, and the Codex-only `agents/openai.yaml`.
- Switched `lineeks-gpt-image-2` to the official OpenAI Images API
  (`https://api.openai.com/v1`); the API key can come from `config.json` or
  `OPENAI_API_KEY`.
- Installation scripts now copy the skill directory exactly; removed the build
  chain (`tools/build.py`, `tools/install.py`, `tools/agents.json`, and `dist/`).
- `tools/check.py` now validates source skills only: standard frontmatter,
  portable layout, ASCII paths, no committed secrets.
- `.claude-plugin/marketplace.json` now exposes `./skills`.
- Documentation aligned with trunk-based development: `main` is the default
  branch, changes merge through PRs with one collaborator approval and green CI.
  `dev` was deleted; its commits remain in `main` history.
- README is a landing page again: one agent prompt for installation, an English
  mirror in `README-EN.md`, and an agent index in `docs/agent-install.md`.
- Commits, PR titles and descriptions, and code comments are English.
- Root layout: installers and template live under `tools/`.

### Removed

- `skills/common/`, `skills/<agent-id>/`, `platforms/*.appendix.md`,
  `agents/openai.yaml`, `tools/build.py`, `tools/install.py`,
  `tools/agents.json`, and `tests/test_build.py`.

## [0.6.0] - 2026-12-08

### Added

- Root `LICENSE` (Apache-2.0).
- `.gitattributes`: LF for scripts and docs, so `install.sh` remains executable
  after a Windows clone.
- `VERSION` and `CHANGELOG.md`; `tools/build.py` injected `version` from
  `VERSION` and removed duplicate version fields from `agents.json`.
- `.github/workflows/ci.yml`: build, validation, tests, and direct-install smoke
  tests.
- `tests/` and `pyproject.toml` (pytest + ruff).
- `template/SKILL.md` and the `tools/new-skill.py` scaffold.
- `.claude-plugin/marketplace.json`: Claude Code plugin distribution (covering
  `common` at the time).
- `docs/install.md`, `docs/skills/lineeks-gpt-image-2.md`, and
  `CONTRIBUTING.md`.
- `license` and `compatibility` fields in skill frontmatter.

### Changed

- `skills/common/lineeks-gpt-image-2` body and platform appendices were written
  in English; the body stayed platform-neutral.
- Direct install copied the skill, appended
  `platforms/<agent>.appendix.md`, then removed `platforms/`, matching the
  enhanced build behavior.
- `tools/` shared `_lib.py` for registry loading, frontmatter parsing, and name
  validation; `check.py` added source checks, explicit secret patterns, and
  appendix comparisons.
- Documentation restructured: README became a landing page, installation moved
  to `docs/install.md`, and skill details plus per-platform install prompts moved
  to `docs/skills/`.
- Renamed `docs/agents.md` to `docs/platforms.md` to avoid confusion with the
  root `AGENTS.md` on case-insensitive file systems.
- Merged `docs/adding-a-skill.md` into `CONTRIBUTING.md`.

### Removed

- `skills/doubao/lineeks-gpt-image-2/`: a byte-for-byte duplicate of the `common`
  image script and config; Doubao differences moved to a platform appendix.

## [0.5.0]

- Added `docs/naming.md`; introduced the Doubao-specific version and fixed the
  `common`-first, platform-override order.

## [0.4.0]

- Split `skills/` by distribution scope: `common/` for every platform,
  `<agent-id>/` for a single platform; installers filtered by scope.

## [0.3.0]

- Source directories became directly usable across platforms
  (`agents/openai.yaml` bundled, adaptive delivery); added `install.ps1` /
  `install.sh` and `AGENTS.md`; the build became an optional enhancement.

## [0.2.0]

- Moved to a `skills/` + `platforms/` multi-platform structure with build and
  install tooling.

## [0.1.0]

- Initial single skill for a single platform (Doubao).
