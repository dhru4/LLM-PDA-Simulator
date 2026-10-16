# Cycle11 resumed probe correction: test-fixture stop

HUMAN_REVIEW_REQUIRED under the owner's retained ANY NEW error instruction.
Same cumulative11; no new cycle allocated. No native probe or QA launch occurred.

The separately versioned probe now uses per-row try/finally release while the
original script remains unchanged. Its offline fixture ran five test methods:
four passed, with one failing read-injection subtest in the remaining method.
The22-row success case, borrowed-reference type/array/serializer failure release,
preexisting-prefix preservation and prior-receipt refusal cases passed.

New issue: TEST_ERROR in the offline fixture, not a simulator or Carb failure.
Settings.get invokes inject('read') for every path except the prefix itself.
Consequently the read fault fires during the prerequisite XR profile getter,
before a probe child is read. The actual receipt correctly reports preconditions,
while the test expects read. The failure was preserved; no fix/retry was executed.

Proposed correction, not implemented:

1. Constrain this fixture's read fault to paths under PREFIX + '/'. Leave
   prerequisite getters, exact-prefix absence checks and production/probe behavior
   unchanged. Preserve all existing assertions and the failed log.
2. Verify that prerequisite reads complete and the injected failure reaches the
   intended child-read boundary. Rerun the five offline methods and retain a new
   receipt; do not rewrite prior evidence.
3. After all tests pass, freeze the corrected fixture and unchanged v2 probe for
   Root review, then execute the previously approved single isolated native probe.
   Its evidence remains prerequisite to choosing a production settings fix.
4. Continue the same settings/cleanup repair chain, frozen Pre-QA, independent
   native admission, unresolved signaling/media and separate installed Meta plus
   remaining Task7 acceptance. Any further new error is reported before repair.

Probe v2 SHA256:
4e0704deb2600d7bd051e1a1fa65b4e85017cfcc0b3094a951d7358f93a74f59.
Evidence: implementation/repair_11/probe-v2.diff, test_probe_v2.py and
probe-v2-tests-01.log. Production source and accepted QA evidence are unchanged.
No commit, push, merge or Task7/Meta validation claim. Stop for owner review.
