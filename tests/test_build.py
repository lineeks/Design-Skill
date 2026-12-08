from pathlib import Path

import _lib
import build


def make_skill(root: Path, scope: str = "common", name: str = "demo-skill") -> Path:
    skill = root / "skills" / scope / name
    (skill / "platforms").mkdir(parents=True)
    (skill / "scripts").mkdir()
    (skill / "SKILL.md").write_text(
        "---\nname: demo-skill\ndescription: Demo skill.\n---\n\n# Demo\n", encoding="utf-8"
    )
    (skill / "scripts" / "run.py").write_text("print('ok')\n", encoding="utf-8")
    (skill / "config.json").write_text("{}\n", encoding="utf-8")
    (skill / "platforms" / "codex.appendix.md").write_text(
        "## Platform adaptation: Codex\n\nUse absolute paths.\n", encoding="utf-8"
    )
    return skill


def test_build_copies_files_and_appends_appendix(tmp_path):
    skill = make_skill(tmp_path)
    agent = {"id": "codex", "appendix": "codex.appendix.md", "frontmatter": {"version": "$VERSION"}}

    out = build.build_skill(
        skill, agent, {"platforms", "config.json"}, tmp_path / "dist", "9.9.9"
    )

    text = (out / "SKILL.md").read_text(encoding="utf-8")
    assert 'version: "9.9.9"' in text
    assert "## Platform adaptation: Codex" in text
    assert text.index("# Demo") < text.index("## Platform adaptation: Codex")
    assert (out / "scripts" / "run.py").exists()
    assert not (out / "config.json").exists()
    assert not (out / "platforms").exists()


def test_build_without_appendix_leaves_body_untouched(tmp_path):
    skill = make_skill(tmp_path)
    agent = {"id": "claude"}

    out = build.build_skill(skill, agent, {"platforms", "config.json"}, tmp_path / "dist", "1.0.0")

    text = (out / "SKILL.md").read_text(encoding="utf-8")
    assert "Platform adaptation" not in text
    assert "# Demo" in text


def test_common_scope_builds_before_platform_scope(tmp_path):
    make_skill(tmp_path, "common")
    make_skill(tmp_path, "doubao")

    scopes = [scope for scope, _ in _lib.iter_scoped_skills(tmp_path / "skills", ["doubao"])]
    assert scopes == ["common", "doubao"]


def test_platform_package_overwrites_common_package(tmp_path):
    common = make_skill(tmp_path, "common")
    platform = make_skill(tmp_path, "doubao")
    (platform / "SKILL.md").write_text(
        "---\nname: demo-skill\ndescription: Doubao only.\n---\n\n# Doubao\n", encoding="utf-8"
    )
    dist = tmp_path / "dist"
    agent = {"id": "doubao", "appendix": "doubao.appendix.md"}

    build.build_skill(common, agent, {"platforms", "config.json"}, dist, "1.0.0")
    out = build.build_skill(platform, agent, {"platforms", "config.json"}, dist, "1.0.0")

    text = (out / "SKILL.md").read_text(encoding="utf-8")
    assert "# Doubao" in text
    assert "# Demo" not in text
