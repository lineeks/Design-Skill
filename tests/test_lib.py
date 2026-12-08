import pytest

import _lib


def test_frontmatter_roundtrip():
    text = '---\nname: demo\ndescription: "Quoted: value"\n---\n\n# Demo\n'
    block, body = _lib.split_frontmatter(text)
    frontmatter = _lib.parse_frontmatter(block)
    assert frontmatter == {"name": "demo", "description": "Quoted: value"}
    assert body == "# Demo"  # splitlines() drops the trailing newline

    dumped = _lib.dump_frontmatter(frontmatter)
    assert dumped.startswith("---\n")
    assert 'description: "Quoted: value"' in dumped
    assert _lib.parse_frontmatter(_lib.split_frontmatter(dumped + "\n\nbody\n")[0]) == frontmatter


def test_frontmatter_requires_closing_delimiter():
    with pytest.raises(_lib.SkillFileError):
        _lib.split_frontmatter("---\nname: demo\n")

    with pytest.raises(_lib.SkillFileError):
        _lib.split_frontmatter("name: demo\n")


def test_parse_frontmatter_ignores_comments_and_blank_lines():
    block = ["# comment", "", "name: demo", "description: Demo."]
    assert _lib.parse_frontmatter(block) == {"name": "demo", "description": "Demo."}


@pytest.mark.parametrize(
    "name,directory,expected",
    [
        ("demo-skill", "demo-skill", 0),
        ("a1-b2", "a1-b2", 0),
        ("Demo-Skill", "Demo-Skill", 1),
        ("-demo", "-demo", 1),
        ("demo--skill", "demo--skill", 1),
        ("demo_skill", "demo_skill", 1),
        ("demo-skill", "other-name", 1),
        ("", "", 1),
    ],
)
def test_name_rules(name, directory, expected):
    problems = _lib.validate_skill_name(name, directory)
    assert len(problems) == expected


def test_name_length_limit():
    too_long = "a" * (_lib.MAX_NAME_LENGTH + 1)
    assert _lib.validate_skill_name(too_long, too_long)


def test_description_rules():
    assert _lib.validate_description("") == ["frontmatter missing description"]
    assert _lib.validate_description("a" * _lib.MAX_DESCRIPTION_LENGTH) == []
    assert _lib.validate_description("a" * (_lib.MAX_DESCRIPTION_LENGTH + 1))


def test_version_token_resolution():
    agent = {"frontmatter": {"version": "$VERSION", "origin": "custom", "empty": ""}}
    assert _lib.resolve_agent_extras(agent, "1.2.3") == {
        "version": "1.2.3",
        "origin": "custom",
    }


def test_read_version_rejects_non_semver(tmp_path):
    path = tmp_path / "VERSION"
    path.write_text("v1.0\n", encoding="utf-8")
    with pytest.raises(ValueError):
        _lib.read_version(path)


def test_find_secrets_flags_literals_and_ignores_placeholders():
    assert _lib.find_secrets('"api_key": "sk-abcdefghijklmnopqrstuvwxyz"')
    assert _lib.find_secrets("Authorization: Bearer abcdefghijklmnopqrstuvwxyz123456")
    assert _lib.find_secrets('"api_key": "real-looking-token-1234"')
    assert not _lib.find_secrets('"api_key": "YOUR_API_KEY"')
    assert not _lib.find_secrets('"api_key": "在这里填令牌"')
    assert not _lib.find_secrets('"api_key": ""')


def test_appendix_for_only_returns_existing_files(tmp_path):
    agent = {"appendix": "codex.appendix.md"}
    assert _lib.appendix_for(tmp_path, agent) is None
    platforms = tmp_path / "platforms"
    platforms.mkdir()
    appendix = platforms / "codex.appendix.md"
    appendix.write_text("## Platform adaptation\n", encoding="utf-8")
    assert _lib.appendix_for(tmp_path, agent) == appendix
    assert _lib.appendix_for(tmp_path, {}) is None
