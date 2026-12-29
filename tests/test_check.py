import check


def _write_skill(root, body, references=("guide.md",)):
    skill = root / "skills" / "demo"
    (skill / "references").mkdir(parents=True, exist_ok=True)
    for name in references:
        (skill / "references" / name).write_text("# Guide\n", encoding="utf-8")
    (skill / "SKILL.md").write_text(body, encoding="utf-8")
    return skill


VALID_BODY = """# Demo

## Capability tiers

| Tier | Available when | What works |
| --- | --- | --- |
| 1. Core | Always | Runs. |

## References

| File | Read when | Covers |
| --- | --- | --- |
| [`references/guide.md`](references/guide.md) | Step 1 | Guide topics |
"""


def test_skill_body_accepts_tiers_and_linked_references(tmp_path):
    skill = _write_skill(tmp_path, VALID_BODY)
    assert check.check_skill_body(skill, VALID_BODY, "skills/demo") == []


def test_skill_body_requires_capability_tiers(tmp_path):
    skill = _write_skill(tmp_path, VALID_BODY)
    body = VALID_BODY.replace("## Capability tiers", "## Modes")
    assert check.check_skill_body(skill, body, "skills/demo") == [
        "skills/demo: SKILL.md must include a '## Capability tiers' section"
    ]


def test_skill_body_requires_references_index(tmp_path):
    skill = _write_skill(tmp_path, VALID_BODY)
    body = VALID_BODY.replace("## References", "## Extra reading")
    assert check.check_skill_body(skill, body, "skills/demo") == [
        "skills/demo: SKILL.md must include a '## References' index"
    ]


def test_skill_body_flags_orphan_reference_file(tmp_path):
    skill = _write_skill(tmp_path, VALID_BODY, references=("guide.md", "notes.md"))
    assert check.check_skill_body(skill, VALID_BODY, "skills/demo") == [
        "skills/demo: references/notes.md is not listed in SKILL.md"
    ]


def test_skill_body_flags_missing_referenced_file(tmp_path):
    skill = _write_skill(tmp_path, VALID_BODY, references=())
    assert check.check_skill_body(skill, VALID_BODY, "skills/demo") == [
        "skills/demo: SKILL.md mentions missing file 'references/guide.md'"
    ]


def test_skill_body_without_references_dir_only_needs_tiers(tmp_path):
    skill = tmp_path / "skills" / "demo"
    skill.mkdir(parents=True)
    assert check.check_skill_body(skill, "## Capability tiers\n\ntext\n", "skills/demo") == []


def _make_repo(root):
    (root / "skills" / "demo").mkdir(parents=True)
    (root / "docs" / "skills").mkdir(parents=True)
    for filename in ("README.md", "README-EN.md", "agent-install.md"):
        (root / filename).write_text("| `demo` | [Details](docs/skills/demo.md) |\n", encoding="utf-8")
    (root / "docs" / "skills" / "demo.md").write_text(
        "See [`SKILL.md`](../../skills/demo/SKILL.md).\n", encoding="utf-8"
    )


def test_catalog_accepts_consistent_docs(tmp_path):
    _make_repo(tmp_path)
    assert check.check_catalog(tmp_path, ["demo"]) == []


def test_catalog_flags_unlisted_skill(tmp_path):
    _make_repo(tmp_path)
    (tmp_path / "README-EN.md").write_text("no skills here\n", encoding="utf-8")
    assert check.check_catalog(tmp_path, ["demo"]) == [
        "README-EN.md: skill 'demo' is not listed"
    ]


def test_catalog_flags_missing_and_orphan_detail_pages(tmp_path):
    _make_repo(tmp_path)
    (tmp_path / "docs" / "skills" / "old-skill.md").write_text("stale\n", encoding="utf-8")
    (tmp_path / "docs" / "skills" / "demo.md").write_text("no link here\n", encoding="utf-8")
    problems = check.check_catalog(tmp_path, ["demo"])
    assert "docs/skills/old-skill.md: no matching skill directory" in problems
    assert "docs/skills/demo.md: must link to skills/demo/SKILL.md" in problems


def test_catalog_flags_dead_detail_link(tmp_path):
    _make_repo(tmp_path)
    (tmp_path / "README.md").write_text(
        "| `demo` | [Details](docs/skills/demo.md) | [Old](docs/skills/old-skill.md) |\n",
        encoding="utf-8",
    )
    assert check.check_catalog(tmp_path, ["demo"]) == [
        "README.md: links to unknown detail page docs/skills/old-skill.md"
    ]
