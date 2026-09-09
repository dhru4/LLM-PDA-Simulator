# Release Process

1. Work on a feature branch.
2. Update tests with the behavior change.
3. Run all validation locally.
4. Update `VERSION` and `CHANGELOG.md` for a release candidate.
5. Build with `python tools/build_extension.py`.
6. Import the generated ZIP into the lab Omniverse application.
7. Complete the manual acceptance checklist in `TEST_MATRIX.md`.
8. Merge only after acceptance.
9. Tag validated `main` as `vX.Y.Z`.

GitHub Actions builds the ZIP on pushes/PRs and can create a release artifact from a
version tag. The GitHub build does not claim PhysX/Omniverse runtime validation.
