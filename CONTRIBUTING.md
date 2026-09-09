# Contributing / Development Workflow

Recommended branches:

- `main`: versions validated in Omniverse.
- `develop`: integrated work awaiting final validation.
- `feature/<name>`: isolated feature work.

Typical workflow:

```bash
git checkout develop
git pull
git checkout -b feature/m9-llm-provider
# edit + test
python tools/validate_project.py
python -m unittest discover -s tests -v
python tools/build_extension.py
```

Import the generated ZIP into Omniverse and run the acceptance test documented for
the feature. After runtime validation, merge to `develop`. Merge to `main` and tag a
release only after the milestone is accepted.

Do not commit participant data, runtime logs, diagnostics, or generated `dist/` files.
