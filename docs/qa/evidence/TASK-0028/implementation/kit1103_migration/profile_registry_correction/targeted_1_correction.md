# Temporary junction helper correction

Initial targeted13-test run completed in152.057s: existing11 tests passed; two new fixture tests failed before creating a junction with cmd `Invalid switch - "Users"`. The helper passed the pinned canonical target as forward-slash text, which mklink parsed as a switch. Corrected only fixture Windows path rendering through Path and added a15-second command timeout. Production validator/policy unchanged, canonical target never written, original failure retained. Same cycle/authority, no new native acceptance or repair count.
