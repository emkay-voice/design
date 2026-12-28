"""tools/settings.py: the README's "Without the control panel" against the code."""
import json
import pathlib
import sys

import pytest

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent / "tools"))
import settings  # noqa: E402

README = """# Skill

## Settings

## Without the control panel

The settings are in `~/.config/mycroft/skills/ovos-skill-x.emkay-voice/settings.json`:

| Setting | Default | What it does |
|---|---|---|
| `music` | `true` | Music |
| `seconds` | `60` | Time |

For example, no music:

```json
{
  "music": false
}
```

Add your line and keep the rest. Restart after changing `seconds`.

The skill keeps `recent` here too; leave it be.

## License
"""
CODE = '''
DEFAULTS = {"music": True}
class Skill:
    def go(self):
        self.settings["recent"] = self.settings.get("seconds", 60)
        other.get("not_ours"), self.gui["neither"]
'''


@pytest.fixture
def repo(tmp_path):
    (tmp_path / "README.md").write_text(README)
    (tmp_path / "__init__.py").write_text(CODE)
    (tmp_path / "pyproject.toml").write_text(
        '[project.entry-points."opm.skill"]\n"ovos-skill-x.emkay-voice" = "ovos_skill_x:X"\n')
    return tmp_path


def change(repo, old, new, file="README.md"):
    text = (repo / file).read_text()
    assert old in text
    (repo / file).write_text(text.replace(old, new))
    return settings.problems(repo)


def test_a_complete_section(repo):
    assert settings.problems(repo) == []


def test_a_new_setting_in_the_code(repo):
    assert change(repo, "other.get(", 'self.settings.get("new"), other.get(', "__init__.py") == ["not in the README: new"]


def test_a_row_taken_away_even_if_it_is_mentioned(repo):
    assert change(repo, "| `seconds` | `60` | Time |\n", "") == ["not in the README: seconds"]


def test_a_new_default_and_a_new_field_on_the_page(repo):
    (repo / "controlpanel.json").write_text(json.dumps({"blocks": [
        {"type": "form", "save": {"settings": True}, "fields": [{"name": "colour"}]},
        {"type": "form", "save": {"send": "ovos.x.add"}, "fields": [{"name": "not_a_setting"}]}]}))
    assert change(repo, '"music": True', '"music": True, "loud": 1', "__init__.py") == ["not in the README: colour, loud"]


def test_a_field_in_settingsmeta(repo):
    (repo / "settingsmeta.json").write_text(json.dumps(
        {"skillMetadata": {"sections": [{"fields": [{"name": "old_style"}, {"type": "label"}]}]}}))
    assert settings.problems(repo) == ["not in the README: old_style"]


def test_no_section(repo):
    assert change(repo, settings.HEADING, "## Something else") == ["no section, but settings: music, recent, seconds"]


def test_no_settings_no_section(repo):
    (repo / "__init__.py").write_text("")
    (repo / "README.md").write_text("# Skill\n")
    assert settings.problems(repo) == []


def test_the_example(repo):
    assert change(repo, '"music": false', '"musik": false') == ["in the example, not in the table: musik"]
    assert change(repo, '"musik": false', '"music": false,') == ["the example is not JSON"]


def test_another_skills_file(repo):
    assert change(repo, "skills/ovos-skill-x.emkay-voice/", "skills/ovos-skill-x/") == [
        "should name skills/ovos-skill-x.emkay-voice/settings.json"]


def test_a_plugins_part_of_mycroft_conf(repo):
    (repo / "pyproject.toml").write_text("")
    where = "`~/.config/mycroft/mycroft.conf`, under `PHAL` → `ovos-PHAL-plugin-x`"
    assert change(repo, "`~/.config/mycroft/skills/ovos-skill-x.emkay-voice/settings.json`", where) == [
        "the example doesn't go in under PHAL → ovos-PHAL-plugin-x"]
    assert change(repo, '"music": false', '"PHAL": {"ovos-PHAL-plugin-x": {"music": false}}') == []


PROVIDER = """# Provider

## Without the control panel

It is turned on in `~/.config/mycroft/skills/ovos-skill-tv.emkay-voice/settings.json`.

First read [the terms](https://example.org/terms). Turning it on
means you have read and accept them:

```json
{
  "accepted": ["x"]
}
```

Its settings are there too, under `providers` → `x`:

| Setting | Default | What it does |
|---|---|---|
| `short` | `false` | Short ones too |

For example:

```json
{
  "providers": {
    "x": {
      "short": true
    }
  }
}
```

Restart.

## License
"""


@pytest.fixture
def tv(tmp_path):
    (tmp_path / "pyproject.toml").write_text('[project.entry-points."ovos.tv.provider"]\nx = "a:X"\n')
    (tmp_path / "__init__.py").write_text('class X:\n    def a(self):\n        return self.settings.get("short")\n')
    (tmp_path / "terms.json").write_text("{}")
    (tmp_path / "README.md").write_text(PROVIDER)
    return tmp_path


def test_a_provider_in_its_skills_file(tv):
    assert settings.problems(tv) == []
    (tv / "README.md").write_text(PROVIDER.replace('"x": {', '"y": {'))
    assert settings.problems(tv) == ["the example doesn't go in under providers → x"]


def test_a_providers_terms_stand_by_the_example(tv):
    for old, new in (("means you have read and accept them", "is easy"), ("[the terms](https://example.org/terms)", "the terms")):
        (tv / "README.md").write_text(PROVIDER.replace(old, new))
        assert "right above the example" in settings.problems(tv)[0]
    (tv / "README.md").write_text(PROVIDER.replace('"accepted": ["x"]', '"accepted": ["x"], "off": []'))
    assert settings.problems(tv) != []


def test_a_provider_with_terms_and_no_section(tv):
    (tv / "README.md").write_text("# Provider\n")
    assert settings.problems(tv) == ["no section, but settings: short", "no section, but terms"]
