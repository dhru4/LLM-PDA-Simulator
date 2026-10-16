The first required `tools/build_extension.py` run succeeded. Its evidence helper
then incorrectly asserted `dist` contained exactly one ZIP, although earlier
Task18/19/20 archives remain present. `checks_runner.log` preserves that error.
The helper now selects the current VERSION0.8.0 documented default output,
preserves all historical archives and the successful first-build log, and runs
only the required second deterministic build before continuing dry runs. This is
an evidence-tool assumption error, not a build/production/QA failure or cycle.
