# The Emkay store

Nobody publishes to the store. A skill or plugin gets there by being well made:

1. It is released on GitHub and published on PyPI.
2. [Klondike](https://andlo.github.io/ovos-klondike-mercantile/) finds it (topics!) and calls it "Looks Complete".
3. The store's nightly test loads it – in Emkay, and on a real OpenVoiceOS like Emkay Home.

The store then shows whether it is for Emkay, for Emkay Home, or both. Skills
are tested with their examples; providers and plugins without examples are
tested by loading without errors and without network calls a browser refuses.

What the store shows comes from the repo: the icon (`skill.json`, else the
README header, else `icon.png`), the name, description and examples from
`skill.json`, and Category and Tags from the README.
