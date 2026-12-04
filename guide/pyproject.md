# pyproject.toml

Standard setuptools packaging, as OpenVoiceOS' own skills and plugins do it.
The fields we always fill:

```toml
[project]
name = "ovos-skill-exercise-coach"
version = "0.1.0a17"
description = "One sentence, the same as the GitHub description."
readme = "README.md"
license = {text = "Apache-2.0"}
authors = [{name = "emkay-voice"}]
maintainers = [{name = "Andreas Lorensen"}]
keywords = ["ovos", "openvoiceos", "skill", "emkay", "…"]

[project.urls]
Homepage = "https://github.com/emkay-voice/ovos-skill-exercise-coach"
Issues = "https://github.com/emkay-voice/ovos-skill-exercise-coach/issues"
Emkay = "https://github.com/emkay-voice/emkay"
Icon = "https://raw.githubusercontent.com/emkay-voice/ovos-skill-exercise-coach/main/icon.png"

[project.entry-points."opm.skill"]
"ovos-skill-exercise-coach.emkay-voice" = "ovos_skill_exercise_coach:ExerciseCoachSkill"
```

- `authors` is emkay-voice, `maintainers` is Andreas Lorensen.
- `Icon` points at the repo's `icon.png` (on the default branch).
- Ship what the skill needs at runtime in `package-data` (locale, pictures, `icon.png`).
- `[project.optional-dependencies] test` holds what the tests need.
