# V3 review revision2 — READY_FOR_ROOT_PROBE_REVIEW

Root requested explicit natural_exit and durable partial outcome if child cleanup
query/termination fails. Added natural_exit separately from actual exit_code and
persist root-exit.json immediately before descendant cleanup. Each child cleanup
error is retained; failed final inventory reports remaining_owned=null, never a
false zero. Failed cleanup cannot produce supervisor success. Early pre-monitor
failure also retains direct Popen exit and natural_exit. No native launch.

Fresh15 offline tests PASS, exit0,0.167s, including new cleanup query/stop exceptions
with actual root exit preserved. Root cleanup and no PID-reuse termination coverage
remain. First review snapshots and logs preserved. Probe/test-probe/recipe unchanged;
all51 sources,77 QA10 files and41 sealed v2 artifacts preserved. The definitive
review pin set is probe-v3-freeze-02.json; supervisor explicitly reads that file.
The initial freeze is superseded, not replaced. Native/portable v3 paths absent.

- `settings-contract-probe-v3.py`: `a5f26c674c873befecfc11b0a0f22e4583de69e63b59366ecb45b4714214c79c`
- `test_probe_v3.py`: `84785ba0de88fea8a3e570b9602dc83ccf11534803e2f1eb27cfac20341961dc`
- `supervisor_v3.py`: `265ad700872ff1fbb4cf183620bc41a3a458a61b2c8d3a2592968bf5b32f76ed`
- `test_supervisor_v3.py`: `513e4072733f8bbccc218602e01affade011dd59aba58a9fd958df51e5412eb6`
- `probe-v3-launch-recipe.json`: `ebb99a3dd255180f9446b86ef673d44f13435097335f3d4fc8ef95b067b8a66a`
- `probe-v3.diff`: `0307f18e3201b037b256f0eb14d8c66e8ec949c1cff02498cd55ee0909db2030`
- `probe-v3-offline-01.log`: `5e7e0f4f2798bb395aa3b2ed2dc26588ffde0e72b89acef59a7e033ba660e941`
- `probe-v3-offline-02.log`: `618c2bb491dda25211efdd741eea3b0c376bc3e134332746846faff6c93205fb`
- `probe-v3-offline-03.log`: `d9761aa5a554d62cfe768d8d44988df67deb025ebfde0d080382b9e90931c50e`
