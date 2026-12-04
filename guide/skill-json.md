# skill.json

Each language has its own `locale/<lang>/skill.json`, in OpenVoiceOS' format.
These are the fields we fill – the rest is OpenVoiceOS' business:

```json
{
  "skill_id": "ovos-skill-exercise-coach.emkay-voice",
  "source": "https://github.com/emkay-voice/ovos-skill-exercise-coach",
  "package_name": "ovos-skill-exercise-coach",
  "pip_spec": "ovos-skill-exercise-coach",
  "license": "Apache-2.0",
  "author": "emkay-voice",
  "name": "Træningscoach",
  "description": "One or two sentences in this language.",
  "examples": ["Things to say, in this language"],
  "tags": ["emkay", "exercise"],
  "icon": "https://raw.githubusercontent.com/emkay-voice/ovos-skill-exercise-coach/main/icon.png"
}
```

- `skill_id` ends in `.emkay-voice`; `author` is `emkay-voice`.
- `name`, `description` and `examples` are translated; everything else is the same in every language.
- `icon` is the raw GitHub URL of the repo's `icon.png`.
- `tags` include `emkay`.

Plugins have no `skill.json`; their icon comes from `icon.png` and pyproject.
